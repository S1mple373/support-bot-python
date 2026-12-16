from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, ChatSession, Message
from app.schemas import SessionResponse, MessageCreate, MessageResponse, ChatReplyResponse
from app.auth import get_current_user
from app.bot import generate_bot_reply

router = APIRouter(prefix="/chat", tags=["Чат"])

@router.post("/session", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_session = ChatSession(user_id=current_user.id)
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@router.post("/message", response_model=ChatReplyResponse)
async def send_message(
    msg_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(ChatSession).filter(ChatSession.id == msg_data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой сессии")

    user_msg = Message(
        session_id=session.id,
        sender="user",
        text=msg_data.text
    )
    db.add(user_msg)

    bot_text = generate_bot_reply(msg_data.text)
    bot_msg = Message(
        session_id=session.id,
        sender="bot",
        text=bot_text
    )
    db.add(bot_msg)

    db.commit()
    db.refresh(user_msg)
    db.refresh(bot_msg)

    return {"user_message": user_msg, "bot_message": bot_msg}

@router.get("/history/{session_id}", response_model=List[MessageResponse])
async def get_history(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к истории этой сессии")

    messages = db.query(Message).filter(Message.session_id == session_id).order_by(Message.id).all()
    return messages
