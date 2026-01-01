from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import ollama
import os

load_dotenv()

app = FastAPI()

API_KEY = os.getenv("API_KEY", "secretkey")
MODEL_NAME = "phi"


class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate(
    data: PromptRequest,
    x_api_key: str = Header(...)
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": data.prompt}
        ]
    )

    return {
        "model": MODEL_NAME,
        "response": response["message"]["content"]
    }

