# app.py
# uvicorn app-1:app --host 0.0.0.0 --port 8000 --reload
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from external.azure.code_generation import generate_code
from external.azure.code_documentation import generate_code_documentation
from logger import log_init

# Initialize FastAPI app
app = FastAPI()

# Initialize logging
log_init()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Content-Type", "Authorization"],
)

# In-memory storage for sessions
sessions = {}

# Define the Request and Response Models for both code generation and documentation
class RequestData(BaseModel):
    input_text: str
    max_tokens: int
    chat_history: List[dict]
    responsible_ai: bool = False

class ResponseData(BaseModel):
    id: str
    input_text: str
    response_text: str
    prompt_tokens: int
    response_tokens: int
    total_tokens: int
    model_role: str
    model_type: str
    input_redacted: str = ""
    output_redacted: str = ""
# WebSocket endpoint to generate code
@app.websocket("/ws/generate_code/")
async def generate_code_websocket(websocket: WebSocket):
    await websocket.accept()
    session_id = str(websocket.client)
    sessions[session_id] = []
    print(f"New connection: {session_id}")
    try:
        while True:
            data = await websocket.receive_json()
            print(f"Received data: {data}")
            request_data = RequestData(**data)
            request_data.chat_history = sessions[session_id]
            result = generate_code(
                request_data.input_text,
                chat_history=request_data.chat_history,
                max_tokens=request_data.max_tokens,
                responsible_ai=request_data.responsible_ai
            )
            if not isinstance(result, dict):
                await websocket.send_json({"error": "Error generating code"})
            else:
                sessions[session_id].append(result)
                await websocket.send_json(result)
                print(f"Sent result: {result}")
    except WebSocketDisconnect:
        sessions.pop(session_id, None)
        print(f"Client disconnected: {session_id}")

# WebSocket endpoint to generate code documentation
@app.websocket("/ws/generate_code_documentation/")
async def generate_code_documentation_websocket(websocket: WebSocket):
    await websocket.accept()
    session_id = str(websocket.client)
    sessions[session_id] = []
    print(f"New connection: {session_id}")
    try:
        while True:
            data = await websocket.receive_json()
            print(f"Received data: {data}")
            request_data = RequestData(**data)
            request_data.chat_history = sessions[session_id]
            result = generate_code_documentation(
                request_data.input_text,
                chat_history=request_data.chat_history,
                max_tokens=request_data.max_tokens,
                responsible_ai=request_data.responsible_ai
            )
            if not isinstance(result, dict):
                await websocket.send_json({"error": "Error generating code documentation"})
            else:
                sessions[session_id].append(result)
                await websocket.send_json(result)
                print(f"Sent result: {result}")
    except WebSocketDisconnect:
        sessions.pop(session_id, None)
        print(f"Client disconnected: {session_id}")
