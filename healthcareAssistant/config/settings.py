"""
Configuration settings for the Healthcare RAG Chatbot.
Loads environment variables and provides application-wide settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4-turbo-preview")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2000"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

# MULTI-MODEL SUPPORT
AVAILABLE_MODELS = {
    "GPT-4 Turbo": "gpt-4-turbo-preview",
    "GPT-4": "gpt-4",
    "GPT-3.5 Turbo": "gpt-3.5-turbo",
    "GPT-4o": "gpt-4o",
    "GPT-4o Mini": "gpt-4o-mini"
}

DEFAULT_MODEL = "GPT-4 Turbo"

# Embedding Model
EMBEDDING_MODEL = "text-embedding-3-small"

# Vector Database Configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))

# Paths
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_BASE_DIR = DATA_DIR / "knowledge_base"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

# Create directories if they don't exist
KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)

# Rate Limiting
MAX_REQUESTS_PER_MINUTE = int(os.getenv("MAX_REQUESTS_PER_MINUTE", "10"))
MAX_REQUESTS_PER_HOUR = int(os.getenv("MAX_REQUESTS_PER_HOUR", "100"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Application Settings
APP_TITLE = "Healthcare Information Assistant"
APP_ICON = "🏥"
PAGE_TITLE = f"{APP_ICON} {APP_TITLE}"

# Medical Disclaimer
MEDICAL_DISCLAIMER = """
⚠️ **Medical Disclaimer**: This chatbot provides general health information for educational purposes only. 
It is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice 
of your physician or other qualified health provider with any questions you may have regarding a medical condition.
"""

# Session Configuration
MAX_CONVERSATION_HISTORY = 10

# Tool Configuration
TOOLS_ENABLED = True
AVAILABLE_TOOLS = [
    "symptom_checker",
    "medication_info",
    "bmi_calculator",
    "appointment_scheduler"
]

# Validation
def validate_config():
    """Validate that required configuration is present."""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set in environment variables")
    return True