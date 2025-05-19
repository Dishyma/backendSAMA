from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

# Esquemas para ChatMessage
class ChatMessageBase(BaseModel):
    content: str = Field(..., description="Contenido del mensaje")

class ChatMessageCreate(ChatMessageBase):
    pass

class ChatMessageUpdate(BaseModel):
    content: Optional[str] = None
    read: Optional[bool] = None

class ChatMessageInDB(ChatMessageBase):
    id: int
    chat_id: int
    sender_id: int
    read: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        orm_mode = True  # Para compatibilidad con versiones anteriores

# Esquemas para Chat
class ChatBase(BaseModel):
    name: Optional[str] = Field(None, description="Nombre opcional para el chat (especialmente para grupos)")
    is_group: bool = Field(False, description="Indica si es un chat grupal")

class ChatCreate(ChatBase):
    participant_ids: List[int] = Field(..., description="IDs de los participantes del chat")

class ChatUpdate(BaseModel):
    name: Optional[str] = None
    is_group: Optional[bool] = None
    participant_ids: Optional[List[int]] = None

class ChatInDB(ChatBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        orm_mode = True  # Para compatibilidad con versiones anteriores

# Esquema para respuesta de chat con información de participantes
class UserInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    profile_picture: Optional[str] = None

    class Config:
        from_attributes = True
        orm_mode = True  # Para compatibilidad con versiones anteriores

class ChatMessage(ChatMessageInDB):
    sender: UserInfo

    class Config:
        from_attributes = True
        orm_mode = True  # Para compatibilidad con versiones anteriores

class Chat(ChatInDB):
    participants: List[UserInfo]
    last_message: Optional[ChatMessage] = None
    unread_count: Optional[int] = 0

    class Config:
        from_attributes = True
        orm_mode = True  # Para compatibilidad con versiones anteriores

# Esquema para WebSocket
class WebSocketMessage(BaseModel):
    type: str = Field(..., description="Tipo de mensaje: 'message', 'typing', 'read'")
    data: dict = Field(..., description="Datos del mensaje")
