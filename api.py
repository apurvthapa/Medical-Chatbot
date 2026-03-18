from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Annotated
 
from chatbot import get_chat_response, serialize_history

api = FastAPI(
    title="Centralised AI API",
    description="Chatbot",
    version="1.0.0",
)

api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatbotInput(BaseModel):
    session_id: Annotated[str, Field(..., description="Unique session ID")]
    user_input: Annotated[str, Field(..., description="User's message")]

class RAGInput(BaseModel):
    query: Annotated[str, Field(..., description="Question to answer from the document")]
    text:  Annotated[str, Field(..., description="Raw document text to search over")]

## Health check
@api.get("/health")
def health_check():
    return {"status": "ok"}


## ChatBot
@api.post("/chatbot")
def chat_bot(request: ChatbotInput):
    response, history = get_chat_response(request.session_id, request.user_input)
    history = serialize_history(history)

    return JSONResponse(
        status_code=200,
        content={
            "session_id": request.session_id,
            "ai_message": response,
            "chat_history": history
        }
    )