from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CodeSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    code_content: Optional[str]=None
    language: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCodeSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    code_content: Optional[str]=None
    language: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Conversations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    mode: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadConversations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    mode: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CreationJobs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    job_type: Optional[str]=None
    prompt_text: Optional[str]=None
    result_url: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadCreationJobs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    job_type: Optional[str]=None
    prompt_text: Optional[str]=None
    result_url: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Documents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    storage_url: Optional[str]=None
    processing_status: Optional[str]=None
    summary: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None


class ReadDocuments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    storage_url: Optional[str]=None
    processing_status: Optional[str]=None
    summary: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MemoryCards(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category: Optional[str]=None
    key_name: Optional[str]=None
    card_value: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    source_conversation_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMemoryCards(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category: Optional[str]=None
    key_name: Optional[str]=None
    card_value: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    source_conversation_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    conversation_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    content: Optional[str]=None
    attachments: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    conversation_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    content: Optional[str]=None
    attachments: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message_text: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message_text: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ResearchReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    report_content: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadResearchReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    report_content: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_tier: Optional[str]=None
    preferred_language: Optional[str]=None
    voice_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_tier: Optional[str]=None
    preferred_language: Optional[str]=None
    voice_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostConversations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    mode: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCreationJobs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    job_type: Optional[str]=None
    prompt_text: Optional[str]=None
    result_url: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCreationJobsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    job_type: Optional[str]=None
    prompt_text: Optional[str]=None
    result_url: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutConversationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    mode: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemoryCards(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category: Optional[str]=None
    key_name: Optional[str]=None
    card_value: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    source_conversation_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMemoryCardsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    category: Optional[str]=None
    key_name: Optional[str]=None
    card_value: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    source_conversation_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDocuments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    storage_url: Optional[str]=None
    processing_status: Optional[str]=None
    summary: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    file_name: Optional[str]=None
    file_type: Optional[str]=None
    storage_url: Optional[str]=None
    processing_status: Optional[str]=None
    summary: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message_text: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCodeSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    code_content: Optional[str]=None
    language: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    conversation_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    content: Optional[str]=None
    attachments: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    content: Optional[str]=None
    attachments: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostResearchReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    report_content: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_tier: Optional[str]=None
    preferred_language: Optional[str]=None
    voice_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutResearchReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    report_content: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCodeSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    code_content: Optional[str]=None
    language: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_tier: Optional[str]=None
    preferred_language: Optional[str]=None
    voice_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    message_text: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCreationJobsIdQueryParams(BaseModel):
    """Query parameter validation for get_creation_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCreationJobsIdQueryParams(BaseModel):
    """Query parameter validation for delete_creation_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetConversationsIdQueryParams(BaseModel):
    """Query parameter validation for get_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteConversationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetResearchReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_research_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMemoryCardsIdQueryParams(BaseModel):
    """Query parameter validation for get_memory_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMemoryCardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_memory_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCodeSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_code_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteResearchReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_research_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCodeSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_code_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
