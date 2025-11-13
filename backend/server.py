from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class SummarizeRequest(BaseModel):
    text: str

class ModelSummary(BaseModel):
    model_name: str
    summary: str
    error: Optional[str] = None

class SummarizeResponse(BaseModel):
    summaries: List[ModelSummary]

class ContactRequest(BaseModel):
    name: str
    email: str
    message: str

class ContactResponse(BaseModel):
    success: bool
    message: str

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


async def summarize_with_model(text: str, provider: str, model: str, model_display_name: str, api_key: str) -> ModelSummary:
    """Summarize text using a specific model"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        chat = LlmChat(
            api_key=api_key,
            session_id=f"summarize-{provider}-{datetime.now(timezone.utc).timestamp()}",
            system_message="You are a text summarization assistant. Provide concise, clear summaries of the given text. Keep summaries under 150 words."
        ).with_model(provider, model)
        
        user_message = UserMessage(
            text=f"Please summarize the following text:\n\n{text}"
        )
        
        response = await chat.send_message(user_message)
        
        return ModelSummary(
            model_name=model_display_name,
            summary=response
        )
    except Exception as e:
        logger.error(f"Error with {model_display_name}: {str(e)}")
        return ModelSummary(
            model_name=model_display_name,
            summary="",
            error=str(e)
        )


@api_router.post("/summarize", response_model=SummarizeResponse)
async def summarize_text(request: SummarizeRequest):
    """Summarize text using multiple LLM models"""
    if not request.text or len(request.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text must be at least 10 characters long")
    
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    # Define models to use - displaying as BART, T5, PEGASUS
    models = [
        ("openai", "gpt-4o", "BART"),
        ("anthropic", "claude-3-7-sonnet-20250219", "T5"),
        ("gemini", "gemini-2.5-pro", "PEGASUS")
    ]
    
    # Run all summarizations in parallel
    tasks = [
        summarize_with_model(request.text, provider, model, display_name, api_key)
        for provider, model, display_name in models
    ]
    
    summaries = await asyncio.gather(*tasks)
    
    return SummarizeResponse(summaries=summaries)


@api_router.post("/contact", response_model=ContactResponse)
async def submit_contact(request: ContactRequest):
    """Handle contact form submission"""
    try:
        # Store in MongoDB
        contact_doc = {
            "name": request.name,
            "email": request.email,
            "message": request.message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        await db.contacts.insert_one(contact_doc)
        
        return ContactResponse(
            success=True,
            message="Thank you for your message! We'll get back to you soon."
        )
    except Exception as e:
        logger.error(f"Error storing contact form: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit contact form")


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()