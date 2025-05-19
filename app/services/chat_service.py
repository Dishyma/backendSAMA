from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc
from fastapi import HTTPException, WebSocket, WebSocketDisconnect
from datetime import datetime

from app.models.chat import Chat, ChatMessage
from app.models.user import User
from app.schemas.chat import ChatCreate, ChatUpdate, ChatMessageCreate

class ConnectionManager:
    """Administra las conexiones WebSocket activas"""
    def __init__(self):
        # Estructura: {user_id: {connection_id: WebSocket}}
        self.active_connections: Dict[int, Dict[str, WebSocket]] = {}
        # Seguimiento de usuarios conectados por chat
        self.chat_users: Dict[int, List[int]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int, connection_id: str):
        """Conecta un usuario a través de WebSocket"""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = {}
        self.active_connections[user_id][connection_id] = websocket
    
    def disconnect(self, user_id: int, connection_id: str):
        """Desconecta un usuario"""
        if user_id in self.active_connections:
            if connection_id in self.active_connections[user_id]:
                del self.active_connections[user_id][connection_id]
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
    
    def is_connected(self, user_id: int) -> bool:
        """Verifica si un usuario está conectado"""
        return user_id in self.active_connections and self.active_connections[user_id]
    
    async def send_personal_message(self, message: Dict[str, Any], user_id: int):
        """Envía un mensaje a un usuario específico en todas sus conexiones activas"""
        if user_id in self.active_connections:
            for websocket in self.active_connections[user_id].values():
                await websocket.send_json(message)
    
    async def broadcast_to_chat(self, message: Dict[str, Any], chat_id: int, exclude_user_id: Optional[int] = None):
        """Envía un mensaje a todos los participantes de un chat"""
        if chat_id in self.chat_users:
            for user_id in self.chat_users[chat_id]:
                if user_id != exclude_user_id:
                    await self.send_personal_message(message, user_id)
    
    def register_user_in_chat(self, user_id: int, chat_id: int):
        """Registra a un usuario como participante activo en un chat"""
        if chat_id not in self.chat_users:
            self.chat_users[chat_id] = []
        if user_id not in self.chat_users[chat_id]:
            self.chat_users[chat_id].append(user_id)
    
    def unregister_user_from_chat(self, user_id: int, chat_id: int):
        """Elimina a un usuario como participante activo de un chat"""
        if chat_id in self.chat_users and user_id in self.chat_users[chat_id]:
            self.chat_users[chat_id].remove(user_id)
            if not self.chat_users[chat_id]:
                del self.chat_users[chat_id]

# Instancia global del administrador de conexiones
manager = ConnectionManager()

class ChatService:
    """Servicio para la gestión de chats y mensajes"""
    
    @staticmethod
    def get_chat(db: Session, chat_id: int) -> Optional[Chat]:
        """Obtiene un chat por su ID"""
        return db.query(Chat).filter(Chat.id == chat_id).first()
    
    @staticmethod
    def get_chat_by_participants(db: Session, user_ids: List[int], is_group: bool = False) -> Optional[Chat]:
        """Busca un chat existente entre los participantes especificados"""
        if is_group:
            return None  # Para chats grupales siempre creamos uno nuevo
        
        if len(user_ids) != 2:
            return None  # Para chats 1-a-1 necesitamos exactamente 2 participantes
        
        # Buscar chats donde ambos usuarios son participantes y no es un grupo
        user1_id, user2_id = user_ids
        
        # Buscar chats donde ambos usuarios son participantes
        chats_with_both_users = db.query(Chat).filter(
            Chat.is_group == False,  # No es un grupo
            Chat.participants.any(User.id == user1_id),
            Chat.participants.any(User.id == user2_id)
        ).all()
        
        # Verificar que el chat tiene exactamente estos dos participantes
        for chat in chats_with_both_users:
            participant_ids = [p.id for p in chat.participants]
            if len(participant_ids) == 2 and set(participant_ids) == set(user_ids):
                return chat
        
        return None
    
    @staticmethod
    def create_chat(db: Session, chat_in: ChatCreate) -> Chat:
        """Crea un nuevo chat"""
        # Verificar si ya existe un chat entre estos participantes (para chats 1-a-1)
        if not chat_in.is_group and len(chat_in.participant_ids) == 2:
            existing_chat = ChatService.get_chat_by_participants(
                db, chat_in.participant_ids, is_group=False
            )
            if existing_chat:
                return existing_chat
        
        # Verificar que todos los participantes existen
        participants = db.query(User).filter(User.id.in_(chat_in.participant_ids)).all()
        if len(participants) != len(chat_in.participant_ids):
            raise HTTPException(status_code=404, detail="Uno o más participantes no existen")
        
        # Crear el nuevo chat
        chat = Chat(
            name=chat_in.name,
            is_group=chat_in.is_group,
            participants=participants
        )
        
        db.add(chat)
        db.commit()
        db.refresh(chat)
        
        return chat
    
    @staticmethod
    def update_chat(db: Session, chat_id: int, chat_in: ChatUpdate) -> Chat:
        """Actualiza un chat existente"""
        chat = ChatService.get_chat(db, chat_id)
        if not chat:
            raise HTTPException(status_code=404, detail="Chat no encontrado")
        
        # Actualizar campos básicos
        if chat_in.name is not None:
            chat.name = chat_in.name
        if chat_in.is_group is not None:
            chat.is_group = chat_in.is_group
        
        # Actualizar participantes si se proporcionan
        if chat_in.participant_ids is not None:
            participants = db.query(User).filter(User.id.in_(chat_in.participant_ids)).all()
            if len(participants) != len(chat_in.participant_ids):
                raise HTTPException(status_code=404, detail="Uno o más participantes no existen")
            chat.participants = participants
        
        db.commit()
        db.refresh(chat)
        
        return chat
    
    @staticmethod
    def delete_chat(db: Session, chat_id: int) -> bool:
        """Elimina un chat"""
        chat = ChatService.get_chat(db, chat_id)
        if not chat:
            raise HTTPException(status_code=404, detail="Chat no encontrado")
        
        db.delete(chat)
        db.commit()
        
        return True
    
    @staticmethod
    def get_user_chats(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Tuple[Chat, Optional[ChatMessage], int]]:
        """Obtiene todos los chats de un usuario con el último mensaje y contador de no leídos"""
        # Subconsulta para obtener el último mensaje de cada chat
        last_message_subquery = db.query(
            ChatMessage.chat_id,
            func.max(ChatMessage.created_at).label("max_date")
        ).group_by(ChatMessage.chat_id).subquery()
        
        # Unir con la tabla de mensajes para obtener el último mensaje completo
        last_messages = db.query(ChatMessage).join(
            last_message_subquery,
            and_(
                ChatMessage.chat_id == last_message_subquery.c.chat_id,
                ChatMessage.created_at == last_message_subquery.c.max_date
            )
        ).subquery()
        
        # Consulta principal para obtener los chats del usuario con el último mensaje
        query = db.query(
            Chat,
            last_messages.c.id.label('last_message_id')
        ).outerjoin(
            last_messages,
            Chat.id == last_messages.c.chat_id
        ).filter(
            Chat.participants.any(User.id == user_id)
        ).order_by(
            desc(last_messages.c.created_at) if last_messages.c.created_at is not None else desc(Chat.updated_at)
        ).offset(skip).limit(limit)
        
        results = []
        for row in query.all():
            chat = row[0]  # El objeto Chat
            last_message_id = row[1]  # El ID del último mensaje (puede ser None)
            # Contar mensajes no leídos
            unread_count = db.query(func.count(ChatMessage.id)).filter(
                ChatMessage.chat_id == chat.id,
                ChatMessage.sender_id != user_id,
                ChatMessage.read == False
            ).scalar()
            
            # Obtener el último mensaje si existe un ID
            last_message = None
            if last_message_id:
                last_message = db.query(ChatMessage).filter(
                    ChatMessage.id == last_message_id
                ).first()
            
            results.append((chat, last_message, unread_count))
        
        return results
    
    @staticmethod
    def get_chat_messages(db: Session, chat_id: int, skip: int = 0, limit: int = 50) -> List[ChatMessage]:
        """Obtiene los mensajes de un chat ordenados por fecha"""
        return db.query(ChatMessage).filter(
            ChatMessage.chat_id == chat_id
        ).order_by(
            desc(ChatMessage.created_at)
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_message(db: Session, chat_id: int, sender_id: int, message_in: ChatMessageCreate) -> ChatMessage:
        """Crea un nuevo mensaje en un chat"""
        # Verificar que el chat existe y el usuario es participante
        chat = db.query(Chat).filter(
            Chat.id == chat_id,
            Chat.participants.any(User.id == sender_id)
        ).first()
        
        if not chat:
            raise HTTPException(status_code=404, detail="Chat no encontrado o usuario no es participante")
        
        # Crear el mensaje
        message = ChatMessage(
            chat_id=chat_id,
            sender_id=sender_id,
            content=message_in.content
        )
        
        db.add(message)
        
        # Actualizar la fecha de actualización del chat
        chat.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(message)
        
        return message
    
    @staticmethod
    def mark_messages_as_read(db: Session, chat_id: int, user_id: int) -> int:
        """Marca como leídos todos los mensajes de un chat que no fueron enviados por el usuario"""
        result = db.query(ChatMessage).filter(
            ChatMessage.chat_id == chat_id,
            ChatMessage.sender_id != user_id,
            ChatMessage.read == False
        ).update({"read": True})
        
        db.commit()
        
        return result
    
    @staticmethod
    def is_user_in_chat(db: Session, user_id: int, chat_id: int) -> bool:
        """Verifica si un usuario es participante de un chat"""
        chat = db.query(Chat).filter(
            Chat.id == chat_id,
            Chat.participants.any(User.id == user_id)
        ).first()
        
        return chat is not None

# Crear instancia del servicio
chat_service = ChatService()
