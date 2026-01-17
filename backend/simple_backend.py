from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import os

app = FastAPI(title="Todo Chatbot API", version="1.0.0")

class HealthCheck(BaseModel):
    status: str = "healthy"
    message: Optional[str] = None

@app.get("/", response_model=HealthCheck)
def read_root():
    return {"status": "healthy", "message": "AI-Powered Todo Chatbot API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)