import os
from typing import List, Literal, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from anthropic import Anthropic

# Load environment variables
load_dotenv()

# Read env values
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307")
PY_PORT = int(os.getenv("PY_PORT", "8000"))

# Validate API key
if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY is missing in the .env file")

# Create client
client = Anthropic(api_key=ANTHROPIC_API_KEY)

# Create FastAPI app
app = FastAPI(title="AI Layer - Chatbot Without RAG")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Types
RoleType = Literal["user", "assistant"]

# Models
class ChatMessage(BaseModel):
    role: RoleType
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []

class ChatResponse(BaseModel):
    reply: str

# Health check
@app.get("/")
def health_check():
    return {
        "status": "success",
        "message": "AI Layer is running",
        "model": ANTHROPIC_MODEL,
        "port": PY_PORT
    }

# Chat endpoint
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        system_prompt = (
            "You are a helpful AI assistant. "
            "Answer clearly, politely, and in simple language."
        )

        messages = []

        # Add history
        for msg in request.history or []:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        # Add current message
        messages.append({
            "role": "user",
            "content": request.message
        })

        # Call Anthropic
        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=500,
            temperature=0.7,
            system=system_prompt,
            messages=messages
        )

        # Extract reply
        reply_text = ""
        for block in response.content:
            if block.type == "text":
                reply_text += block.text

        return ChatResponse(reply=reply_text.strip())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Run server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",          # make sure file name is app.py
        host="127.0.0.1",  # 🔥 IMPORTANT CHANGE
        port=PY_PORT,
        reload=True
    )