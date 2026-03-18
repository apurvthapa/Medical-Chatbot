from helperfunction import convert_doctors_dict, SYSTEM_PROMPT, is_valid_input
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import pandas as pd
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()
df = pd.read_excel("doctor-dataset/doctors.xlsx")

doctors_dict = convert_doctors_dict(df)

prompt = SYSTEM_PROMPT + str(doctors_dict)

model = ChatOpenAI()
session_store: dict[str, list] = {}

def get_chat_response(session_id: str, user_input: str) -> str:

    valid, reason = is_valid_input(user_input)
    if not valid:
        return f"Invalid input: {reason}", session_store.get(session_id, [])

    # Get or create session history
    if session_id not in session_store:
        session_store[session_id] = []

    history = session_store[session_id]

    # Add user message to history
    history.append(HumanMessage(content=user_input))

    # Build full message list
    messages = [SystemMessage(content=prompt)] + history

    # Call LLM
    result = model.invoke(messages)

    # Save AI reply to history
    history.append(AIMessage(content=result.content))

    return result.content, history

def serialize_history(history):
    chat = []
    for msg in history:
        if isinstance(msg, HumanMessage):
            role = "user"
        elif isinstance(msg, AIMessage):
            role = "assistant"
        else:
            role = "system"

        chat.append({
            "role": role,
            "content": msg.content
        })
    return chat