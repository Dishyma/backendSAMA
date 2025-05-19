from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query, Path
from sqlalchemy.orm import Session
import json
import uuid

from app.core.database import get_db
from app.core.decorators import get_current_user
from app.models.user import User
from app.models.chat import ChatMessage as ChatMessageModel
from app.schemas.chat import ChatCreate, ChatUpdate, Chat, ChatMessage, ChatMessageCreate, WebSocketMessage
from app.services.chat_service import chat_service, manager

router = APIRouter()

# Rutas REST para gestión de chats
@router.post("/", response_model=Chat, status_code=201)
def create_chat(
    chat_in: ChatCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crea un nuevo chat entre usuarios.
    
    Este endpoint permite crear conversaciones tanto individuales (1-a-1) como grupales.
    Para chats individuales, si ya existe una conversación entre los dos participantes,
    retornará la conversación existente en lugar de crear una nueva.
    
    Parameters:
    - chat_in: Datos para la creación del chat (participantes, nombre opcional, etc.)
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Objeto Chat creado con información de participantes
    
    Ejemplos de uso:
    - Crear chat 1-a-1: {"participant_ids": [2], "is_group": false}
    - Crear chat grupal: {"participant_ids": [2, 3, 4], "name": "Grupo de estudio", "is_group": true}
    """
    # Asegurarse de que el usuario actual sea uno de los participantes
    if current_user.id not in chat_in.participant_ids:
        chat_in.participant_ids.append(current_user.id)
    
    chat = chat_service.create_chat(db, chat_in)
    
    # Preparar la respuesta con el formato adecuado
    result = Chat.from_orm(chat)
    
    # Obtener el último mensaje si existe
    messages = chat_service.get_chat_messages(db, chat.id, limit=1)
    if messages:
        result.last_message = ChatMessage.from_orm(messages[0])
    
    # Contar mensajes no leídos para el usuario actual
    unread_count = db.query(ChatMessageModel).filter(
        ChatMessageModel.chat_id == chat.id,
        ChatMessageModel.sender_id != current_user.id,
        ChatMessageModel.read == False
    ).count()
    result.unread_count = unread_count
    
    return result

@router.get("/", response_model=List[Chat])
def get_user_chats(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene todos los chats del usuario autenticado.
    
    Retorna una lista de todas las conversaciones en las que participa el usuario,
    incluyendo tanto chats individuales como grupales. Los chats se ordenan por
    la fecha del último mensaje (los más recientes primero).
    
    Parameters:
    - skip: Número de chats a omitir (para paginación)
    - limit: Número máximo de chats a retornar
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Lista de objetos Chat con información de participantes, último mensaje y
      cantidad de mensajes no leídos
    """
    chat_results = chat_service.get_user_chats(db, current_user.id, skip, limit)
    
    # Formatear la respuesta
    result = []
    for chat, last_message, unread_count in chat_results:
        chat_data = Chat.from_orm(chat)
        if last_message:
            chat_data.last_message = ChatMessage.from_orm(last_message)
        chat_data.unread_count = unread_count
        result.append(chat_data)
    
    return result

@router.get("/{chat_id}", response_model=Chat)
def get_chat(
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat a consultar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene la información de un chat específico por su ID.
    
    Este endpoint retorna la información detallada de un chat, incluyendo sus
    participantes, último mensaje y cantidad de mensajes no leídos. El usuario
    debe ser participante del chat para poder acceder a esta información.
    
    Parameters:
    - chat_id: Identificador único del chat
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Objeto Chat con información detallada
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    - 404 Not Found: Si el chat no existe
    """
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para acceder a este chat")
    
    chat = chat_service.get_chat(db, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat no encontrado")
    
    # Preparar la respuesta
    result = Chat.from_orm(chat)
    
    # Obtener el último mensaje si existe
    messages = chat_service.get_chat_messages(db, chat.id, limit=1)
    if messages:
        result.last_message = ChatMessage.from_orm(messages[0])
    
    # Contar mensajes no leídos
    unread_count = db.query(ChatMessageModel).filter(
        ChatMessageModel.chat_id == chat.id,
        ChatMessageModel.sender_id != current_user.id,
        ChatMessageModel.read == False
    ).count()
    result.unread_count = unread_count
    
    return result

@router.put("/{chat_id}", response_model=Chat)
def update_chat(
    chat_in: ChatUpdate,
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat a actualizar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualiza la información de un chat existente.
    
    Permite modificar atributos como el nombre del chat, su tipo (grupal o individual)
    y los participantes. El usuario debe ser participante del chat para poder modificarlo.
    
    Parameters:
    - chat_in: Datos a actualizar (nombre, tipo, participantes)
    - chat_id: Identificador único del chat
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Objeto Chat actualizado con información detallada
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    - 404 Not Found: Si el chat no existe
    
    Ejemplos de uso:
    - Cambiar nombre: {"name": "Nuevo nombre"}
    - Agregar participantes: {"participant_ids": [1, 2, 3, 4]}
    """
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para modificar este chat")
    
    chat = chat_service.update_chat(db, chat_id, chat_in)
    
    # Preparar la respuesta
    result = Chat.from_orm(chat)
    
    # Obtener el último mensaje si existe
    messages = chat_service.get_chat_messages(db, chat.id, limit=1)
    if messages:
        result.last_message = ChatMessage.from_orm(messages[0])
    
    return result

@router.delete("/{chat_id}", status_code=200)
def delete_chat(
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat a eliminar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Elimina un chat existente y todos sus mensajes asociados.
    
    Este endpoint elimina completamente un chat y todos sus mensajes de la base de datos.
    El usuario debe ser participante del chat para poder eliminarlo. Esta operación es
    irreversible.
    
    Parameters:
    - chat_id: Identificador único del chat a eliminar
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Mensaje de confirmación de la eliminación
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    - 404 Not Found: Si el chat no existe
    """

    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para eliminar este chat")
    
    chat_service.delete_chat(db, chat_id)
    
    return {"message": "Chat eliminado correctamente"}

@router.get("/{chat_id}/messages", response_model=List[ChatMessage])
def get_chat_messages(
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene el historial de mensajes de un chat específico.
    
    Retorna una lista de mensajes ordenados por fecha de creación (los más recientes primero).
    Al acceder a este endpoint, todos los mensajes no leídos enviados por otros usuarios serán
    marcados automáticamente como leídos.
    
    Parameters:
    - chat_id: Identificador único del chat
    - skip: Número de mensajes a omitir (para paginación)
    - limit: Número máximo de mensajes a retornar
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Lista de objetos ChatMessage con información del remitente
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    """
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para acceder a este chat")
    
    messages = chat_service.get_chat_messages(db, chat_id, skip, limit)
    
    # Marcar mensajes como leídos
    chat_service.mark_messages_as_read(db, chat_id, current_user.id)
    
    return messages

@router.post("/{chat_id}/messages", response_model=ChatMessage, status_code=201)
def create_message(
    message_in: ChatMessageCreate,
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crea un nuevo mensaje en un chat específico.
    
    Este endpoint permite enviar un mensaje a un chat. El mensaje se asociará al usuario
    autenticado como remitente. Para los demás participantes del chat conectados por WebSocket,
    el mensaje se enviará en tiempo real.
    
    Parameters:
    - message_in: Contenido del mensaje a enviar
    - chat_id: Identificador único del chat
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual (remitente del mensaje)
    
    Returns:
    - Objeto ChatMessage creado con información del remitente
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    
    Ejemplo de uso:
    - Enviar mensaje: {"content": "Hola, ¿cómo estás?"}
    """
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para enviar mensajes a este chat")
    
    message = chat_service.create_message(db, chat_id, current_user.id, message_in)
    
    return message

@router.post("/{chat_id}/read", status_code=200)
def mark_as_read(
    chat_id: int = Path(..., title="ID del chat", description="Identificador único del chat"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Marca todos los mensajes no leídos de un chat como leídos.
    
    Este endpoint permite marcar todos los mensajes enviados por otros usuarios en un chat
    como leídos por el usuario actual. Útil para indicar que el usuario ha visto todos los
    mensajes pendientes.
    
    Parameters:
    - chat_id: Identificador único del chat
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Mensaje de confirmación con el número de mensajes marcados como leídos
    
    Raises:
    - 403 Forbidden: Si el usuario no es participante del chat
    """
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, current_user.id, chat_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para acceder a este chat")
    
    count = chat_service.mark_messages_as_read(db, chat_id, current_user.id)
    
    return {"message": f"{count} mensajes marcados como leídos"}

# WebSocket para chat en tiempo real
@router.websocket("/ws/{chat_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    chat_id: int,
    token: str = Query(..., description="Token JWT de autenticación"),
    db: Session = Depends(get_db)
):
    """
    Endpoint WebSocket para comunicación en tiempo real en un chat.
    
    Este endpoint permite establecer una conexión WebSocket para intercambiar mensajes
    en tiempo real dentro de un chat específico. La conexión requiere un token JWT
    de autenticación válido y que el usuario sea participante del chat.
    
    Una vez establecida la conexión, el cliente puede enviar y recibir diferentes tipos de mensajes:
    - Mensajes de texto (type: "message")
    - Notificaciones de escritura (type: "typing")
    - Confirmaciones de lectura (type: "read")
    
    Además, el servidor notificará a los demás participantes del chat cuando un usuario
    se conecte ("user_connected") o se desconecte ("user_disconnected").
    
    Parameters:
    - websocket: Objeto WebSocket para la conexión
    - chat_id: Identificador único del chat
    - token: Token JWT de autenticación
    - db: Sesión de base de datos
    
    Ejemplos de mensajes a enviar:
    - Mensaje de texto: {"type": "message", "data": {"content": "Hola"}} 
    - Notificación de escritura: {"type": "typing", "data": {"is_typing": true}}
    - Marcar como leídos: {"type": "read", "data": {}}  
    """

    # Verificar token y obtener usuario
    from app.services.auth import auth_service
    try:
        user = auth_service.get_current_user_from_token(db, token)
    except:
        await websocket.close(code=1008)  # Policy Violation
        return
    
    # Verificar que el usuario es participante del chat
    if not chat_service.is_user_in_chat(db, user.id, chat_id):
        await websocket.close(code=1003)  # Unsupported Data
        return
    
    # Generar un ID único para esta conexión
    connection_id = str(uuid.uuid4())
    
    try:
        # Aceptar conexión
        await manager.connect(websocket, user.id, connection_id)
        
        # Registrar usuario en el chat
        manager.register_user_in_chat(user.id, chat_id)
        
        # Notificar a otros usuarios que este usuario está en línea
        await manager.broadcast_to_chat(
            {
                "type": "user_connected",
                "data": {
                    "user_id": user.id,
                    "chat_id": chat_id
                }
            },
            chat_id,
            exclude_user_id=user.id
        )
        
        # Procesar mensajes
        while True:
            # Recibir mensaje del WebSocket
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Validar el mensaje
            try:
                message = WebSocketMessage(**message_data)
            except:
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": "Formato de mensaje inválido"}
                })
                continue
            
            # Procesar según el tipo de mensaje
            if message.type == "message":
                # Crear mensaje en la base de datos
                message_in = ChatMessageCreate(content=message.data.get("content", ""))
                db_message = chat_service.create_message(db, chat_id, user.id, message_in)
                
                # Convertir a formato de respuesta
                response_message = ChatMessage.from_orm(db_message)
                
                # Enviar a todos los participantes del chat
                await manager.broadcast_to_chat(
                    {
                        "type": "new_message",
                        "data": response_message.dict()
                    },
                    chat_id
                )
            
            elif message.type == "typing":
                # Notificar que el usuario está escribiendo
                await manager.broadcast_to_chat(
                    {
                        "type": "typing",
                        "data": {
                            "user_id": user.id,
                            "chat_id": chat_id,
                            "is_typing": message.data.get("is_typing", True)
                        }
                    },
                    chat_id,
                    exclude_user_id=user.id
                )
            
            elif message.type == "read":
                # Marcar mensajes como leídos
                count = chat_service.mark_messages_as_read(db, chat_id, user.id)
                
                # Notificar que los mensajes fueron leídos
                await manager.broadcast_to_chat(
                    {
                        "type": "messages_read",
                        "data": {
                            "user_id": user.id,
                            "chat_id": chat_id,
                            "count": count
                        }
                    },
                    chat_id
                )
    
    except WebSocketDisconnect:
        # Desconectar usuario
        manager.disconnect(user.id, connection_id)
        manager.unregister_user_from_chat(user.id, chat_id)
        
        # Notificar a otros usuarios que este usuario se desconectó
        await manager.broadcast_to_chat(
            {
                "type": "user_disconnected",
                "data": {
                    "user_id": user.id,
                    "chat_id": chat_id
                }
            },
            chat_id
        )
