from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import crud, schemas, chatbot

router = APIRouter(
    prefix="/api/chatbot",
    tags=["Chatbot"]
)

@router.post("/chat", response_model=schemas.ChatResponse)
def chat_with_bot(request: schemas.ChatRequest, db: Session = Depends(get_db)):
    try:
        response = chatbot.get_chatbot_response(db, request.message, request.history)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred in the AI engine: {str(e)}"
        )

@router.post("/escalate", response_model=schemas.EscalationResponse)
def escalate_issue(escalation: schemas.EscalationCreate, db: Session = Depends(get_db)):
    try:
        db_esc = crud.create_escalation(db, escalation)
        return db_esc
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create escalation ticket: {str(e)}"
        )

@router.get("/escalations", response_model=List[schemas.EscalationResponse])
def read_escalations(db: Session = Depends(get_db)):
    escalations = crud.get_escalations(db)
    return escalations
