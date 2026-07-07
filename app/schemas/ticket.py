from datetime import datetime

from pydantic import BaseModel


class TicketCreate(BaseModel):
    title: str
    description: str


class TicketStatusUpdate(BaseModel):
    status: str


class ReplyCreate(BaseModel):
    message: str


class ReplyOut(BaseModel):
    id: int
    message: str
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    status: str
    user_id: int
    created_at: datetime
    updated_at: datetime
    replies: list[ReplyOut] = []

    model_config = {"from_attributes": True}


class TicketShort(BaseModel):
    id: int
    title: str
    status: str
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
