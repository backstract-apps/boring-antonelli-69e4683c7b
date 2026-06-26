from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_conversations(
    request: Request,
    db: Session,
    raw_data: schemas.PostConversations,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    mode: str = raw_data.mode
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "mode": mode,
        "title": title,
        "user_id": user_id,
        "is_pinned": is_pinned,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_conversations = models.Conversations(**record_to_be_added)
    db.add(new_conversations)
    db.commit()
    db.refresh(new_conversations)
    conversations_inserted_record = new_conversations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_inserted_record": conversations_inserted_record},
    }
    return res


async def get_creation_jobs(
    request: Request,
    db: Session,
):

    query = db.query(models.CreationJobs)

    creation_jobs_all = query.all()
    creation_jobs_all = (
        [new_data.to_dict() for new_data in creation_jobs_all]
        if creation_jobs_all
        else creation_jobs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creation_jobs_all": creation_jobs_all},
    }
    return res


async def get_creation_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreationJobs)
    query = query.filter(and_(models.CreationJobs.id == id))

    creation_jobs_one = query.first()

    creation_jobs_one = (
        (
            creation_jobs_one.to_dict()
            if hasattr(creation_jobs_one, "to_dict")
            else vars(creation_jobs_one)
        )
        if creation_jobs_one
        else creation_jobs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creation_jobs_one": creation_jobs_one},
    }
    return res


async def post_creation_jobs(
    request: Request,
    db: Session,
    raw_data: schemas.PostCreationJobs,
):
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    prompt_text: str = raw_data.prompt_text
    result_url: str = raw_data.result_url
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "job_type": job_type,
        "result_url": result_url,
        "prompt_text": prompt_text,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_creation_jobs = models.CreationJobs(**record_to_be_added)
    db.add(new_creation_jobs)
    db.commit()
    db.refresh(new_creation_jobs)
    creation_jobs_inserted_record = new_creation_jobs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creation_jobs_inserted_record": creation_jobs_inserted_record},
    }
    return res


async def put_creation_jobs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCreationJobsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    prompt_text: str = raw_data.prompt_text
    result_url: str = raw_data.result_url
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.CreationJobs)
    query = query.filter(and_(models.CreationJobs.id == id))
    creation_jobs_edited_record = query.first()

    if creation_jobs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "job_type": job_type,
            "result_url": result_url,
            "prompt_text": prompt_text,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(creation_jobs_edited_record, key, value)

        db.commit()

        db.refresh(creation_jobs_edited_record)

        creation_jobs_edited_record = (
            creation_jobs_edited_record.to_dict()
            if hasattr(creation_jobs_edited_record, "to_dict")
            else vars(creation_jobs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creation_jobs_edited_record": creation_jobs_edited_record},
    }
    return res


async def delete_creation_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreationJobs)
    query = query.filter(and_(models.CreationJobs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        creation_jobs_deleted = record_to_delete.to_dict()
    else:
        creation_jobs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creation_jobs_deleted": creation_jobs_deleted},
    }
    return res


async def get_conversations(
    request: Request,
    db: Session,
):

    query = db.query(models.Conversations)

    conversations_all = query.all()
    conversations_all = (
        [new_data.to_dict() for new_data in conversations_all]
        if conversations_all
        else conversations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_all": conversations_all},
    }
    return res


async def get_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    conversations_one = query.first()

    conversations_one = (
        (
            conversations_one.to_dict()
            if hasattr(conversations_one, "to_dict")
            else vars(conversations_one)
        )
        if conversations_one
        else conversations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_one": conversations_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_conversations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutConversationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    mode: str = raw_data.mode
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))
    conversations_edited_record = query.first()

    if conversations_edited_record:
        for key, value in {
            "id": id,
            "mode": mode,
            "title": title,
            "user_id": user_id,
            "is_pinned": is_pinned,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(conversations_edited_record, key, value)

        db.commit()

        db.refresh(conversations_edited_record)

        conversations_edited_record = (
            conversations_edited_record.to_dict()
            if hasattr(conversations_edited_record, "to_dict")
            else vars(conversations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_edited_record": conversations_edited_record},
    }
    return res


async def get_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.Documents)

    documents_all = query.all()
    documents_all = (
        [new_data.to_dict() for new_data in documents_all]
        if documents_all
        else documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_all": documents_all},
    }
    return res


async def get_memory_cards(
    request: Request,
    db: Session,
):

    query = db.query(models.MemoryCards)

    memory_cards_all = query.all()
    memory_cards_all = (
        [new_data.to_dict() for new_data in memory_cards_all]
        if memory_cards_all
        else memory_cards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_all": memory_cards_all},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def delete_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        conversations_deleted = record_to_delete.to_dict()
    else:
        conversations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_deleted": conversations_deleted},
    }
    return res


async def get_research_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.ResearchReports)

    research_reports_all = query.all()
    research_reports_all = (
        [new_data.to_dict() for new_data in research_reports_all]
        if research_reports_all
        else research_reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"research_reports_all": research_reports_all},
    }
    return res


async def get_code_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.CodeSessions)

    code_sessions_all = query.all()
    code_sessions_all = (
        [new_data.to_dict() for new_data in code_sessions_all]
        if code_sessions_all
        else code_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"code_sessions_all": code_sessions_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_research_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ResearchReports)
    query = query.filter(and_(models.ResearchReports.id == id))

    research_reports_one = query.first()

    research_reports_one = (
        (
            research_reports_one.to_dict()
            if hasattr(research_reports_one, "to_dict")
            else vars(research_reports_one)
        )
        if research_reports_one
        else research_reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"research_reports_one": research_reports_one},
    }
    return res


async def get_memory_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))

    memory_cards_one = query.first()

    memory_cards_one = (
        (
            memory_cards_one.to_dict()
            if hasattr(memory_cards_one, "to_dict")
            else vars(memory_cards_one)
        )
        if memory_cards_one
        else memory_cards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_one": memory_cards_one},
    }
    return res


async def post_memory_cards(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemoryCards,
):
    user_id: Union[int, float] = raw_data.user_id
    category: str = raw_data.category
    key_name: str = raw_data.key_name
    card_value: str = raw_data.card_value
    is_active: Union[int, float] = raw_data.is_active
    source_conversation_id: Union[int, float] = raw_data.source_conversation_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "category": category,
        "key_name": key_name,
        "is_active": is_active,
        "card_value": card_value,
        "created_at_dt": created_at_dt,
        "source_conversation_id": source_conversation_id,
    }
    new_memory_cards = models.MemoryCards(**record_to_be_added)
    db.add(new_memory_cards)
    db.commit()
    db.refresh(new_memory_cards)
    memory_cards_inserted_record = new_memory_cards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_inserted_record": memory_cards_inserted_record},
    }
    return res


async def put_memory_cards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMemoryCardsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category: str = raw_data.category
    key_name: str = raw_data.key_name
    card_value: str = raw_data.card_value
    is_active: Union[int, float] = raw_data.is_active
    source_conversation_id: Union[int, float] = raw_data.source_conversation_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))
    memory_cards_edited_record = query.first()

    if memory_cards_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "category": category,
            "key_name": key_name,
            "is_active": is_active,
            "card_value": card_value,
            "created_at_dt": created_at_dt,
            "source_conversation_id": source_conversation_id,
        }.items():
            setattr(memory_cards_edited_record, key, value)

        db.commit()

        db.refresh(memory_cards_edited_record)

        memory_cards_edited_record = (
            memory_cards_edited_record.to_dict()
            if hasattr(memory_cards_edited_record, "to_dict")
            else vars(memory_cards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_edited_record": memory_cards_edited_record},
    }
    return res


async def delete_memory_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memory_cards_deleted = record_to_delete.to_dict()
    else:
        memory_cards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_deleted": memory_cards_deleted},
    }
    return res


async def get_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    documents_one = query.first()

    documents_one = (
        (
            documents_one.to_dict()
            if hasattr(documents_one, "to_dict")
            else vars(documents_one)
        )
        if documents_one
        else documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_one": documents_one},
    }
    return res


async def post_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostDocuments,
):
    user_id: Union[int, float] = raw_data.user_id
    file_name: str = raw_data.file_name
    file_type: str = raw_data.file_type
    storage_url: str = raw_data.storage_url
    processing_status: str = raw_data.processing_status
    summary: str = raw_data.summary
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "summary": summary,
        "user_id": user_id,
        "file_name": file_name,
        "file_type": file_type,
        "storage_url": storage_url,
        "uploaded_at_dt": uploaded_at_dt,
        "processing_status": processing_status,
    }
    new_documents = models.Documents(**record_to_be_added)
    db.add(new_documents)
    db.commit()
    db.refresh(new_documents)
    documents_inserted_record = new_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_inserted_record": documents_inserted_record},
    }
    return res


async def put_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDocumentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    file_name: str = raw_data.file_name
    file_type: str = raw_data.file_type
    storage_url: str = raw_data.storage_url
    processing_status: str = raw_data.processing_status
    summary: str = raw_data.summary
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))
    documents_edited_record = query.first()

    if documents_edited_record:
        for key, value in {
            "id": id,
            "summary": summary,
            "user_id": user_id,
            "file_name": file_name,
            "file_type": file_type,
            "storage_url": storage_url,
            "uploaded_at_dt": uploaded_at_dt,
            "processing_status": processing_status,
        }.items():
            setattr(documents_edited_record, key, value)

        db.commit()

        db.refresh(documents_edited_record)

        documents_edited_record = (
            documents_edited_record.to_dict()
            if hasattr(documents_edited_record, "to_dict")
            else vars(documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_edited_record": documents_edited_record},
    }
    return res


async def delete_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        documents_deleted = record_to_delete.to_dict()
    else:
        documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_deleted": documents_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kY-2EMsL0xt26Afto34xriJBnCKccaIYbbJDb0JPCYo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_code_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CodeSessions)
    query = query.filter(and_(models.CodeSessions.id == id))

    code_sessions_one = query.first()

    code_sessions_one = (
        (
            code_sessions_one.to_dict()
            if hasattr(code_sessions_one, "to_dict")
            else vars(code_sessions_one)
        )
        if code_sessions_one
        else code_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"code_sessions_one": code_sessions_one},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    message_text: str = raw_data.message_text
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "user_id": user_id,
        "message_text": message_text,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def post_code_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCodeSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    code_content: str = raw_data.code_content
    language: str = raw_data.language
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "language": language,
        "code_content": code_content,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_code_sessions = models.CodeSessions(**record_to_be_added)
    db.add(new_code_sessions)
    db.commit()
    db.refresh(new_code_sessions)
    code_sessions_inserted_record = new_code_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"code_sessions_inserted_record": code_sessions_inserted_record},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    role: str = raw_data.role
    content: str = raw_data.content
    attachments: str = raw_data.attachments
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "content": content,
        "attachments": attachments,
        "created_at_dt": created_at_dt,
        "conversation_id": conversation_id,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    role: str = raw_data.role
    content: str = raw_data.content
    attachments: str = raw_data.attachments
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "content": content,
            "attachments": attachments,
            "created_at_dt": created_at_dt,
            "conversation_id": conversation_id,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kY-2EMsL0xt26Afto34xriJBnCKccaIYbbJDb0JPCYo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_research_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostResearchReports,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    report_content: str = raw_data.report_content
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "query_text": query_text,
        "created_at_dt": created_at_dt,
        "report_content": report_content,
        "completed_at_dt": completed_at_dt,
    }
    new_research_reports = models.ResearchReports(**record_to_be_added)
    db.add(new_research_reports)
    db.commit()
    db.refresh(new_research_reports)
    research_reports_inserted_record = new_research_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"research_reports_inserted_record": research_reports_inserted_record},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    subscription_tier: str = raw_data.subscription_tier
    preferred_language: str = raw_data.preferred_language
    voice_enabled: Union[int, float] = raw_data.voice_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "voice_enabled": voice_enabled,
        "subscription_tier": subscription_tier,
        "preferred_language": preferred_language,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_research_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutResearchReportsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    report_content: str = raw_data.report_content
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.ResearchReports)
    query = query.filter(and_(models.ResearchReports.id == id))
    research_reports_edited_record = query.first()

    if research_reports_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "query_text": query_text,
            "created_at_dt": created_at_dt,
            "report_content": report_content,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(research_reports_edited_record, key, value)

        db.commit()

        db.refresh(research_reports_edited_record)

        research_reports_edited_record = (
            research_reports_edited_record.to_dict()
            if hasattr(research_reports_edited_record, "to_dict")
            else vars(research_reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"research_reports_edited_record": research_reports_edited_record},
    }
    return res


async def put_code_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCodeSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    code_content: str = raw_data.code_content
    language: str = raw_data.language
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CodeSessions)
    query = query.filter(and_(models.CodeSessions.id == id))
    code_sessions_edited_record = query.first()

    if code_sessions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "language": language,
            "code_content": code_content,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(code_sessions_edited_record, key, value)

        db.commit()

        db.refresh(code_sessions_edited_record)

        code_sessions_edited_record = (
            code_sessions_edited_record.to_dict()
            if hasattr(code_sessions_edited_record, "to_dict")
            else vars(code_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"code_sessions_edited_record": code_sessions_edited_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    subscription_tier: str = raw_data.subscription_tier
    preferred_language: str = raw_data.preferred_language
    voice_enabled: Union[int, float] = raw_data.voice_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "voice_enabled": voice_enabled,
            "subscription_tier": subscription_tier,
            "preferred_language": preferred_language,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    message_text: str = raw_data.message_text
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "user_id": user_id,
            "message_text": message_text,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def delete_research_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ResearchReports)
    query = query.filter(and_(models.ResearchReports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        research_reports_deleted = record_to_delete.to_dict()
    else:
        research_reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"research_reports_deleted": research_reports_deleted},
    }
    return res


async def delete_code_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CodeSessions)
    query = query.filter(and_(models.CodeSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        code_sessions_deleted = record_to_delete.to_dict()
    else:
        code_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"code_sessions_deleted": code_sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcnlhdmVlci55YWRhdjI4QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImI4YTA0NzMxZWQ0NTQ4MThiYjdlYTYzMTEyNDFmZGYzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkFyeWF2ZWVyWWFkYXYiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODMwNTY0NjgsICJleHBpcnlfdGltZSI6IDE3ODMwNTY0Njh9PZkTLjP4JvFGwxum8ZA4ZNWRVBfF8mq8ekAlFq4GXZPtxNO2ae5BvSka4TAqOq0k3uVkC-W-ud4xpXgq5zUgBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_da1fdc2e9eec4d5897d35815a651049c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """kY-2EMsL0xt26Afto34xriJBnCKccaIYbbJDb0JPCYo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
