import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"

# Model Generation Config
GENERATION_CONFIG = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}

# App Configuration
APP_TITLE = "TalentScout Hiring Assistant"
EXIT_KEYWORDS = ["exit", "quit", "bye", "goodbye", "done", "stop"]

# Conversation Stages
CONVERSATION_STAGES = [
    "greeting",
    "collect_name",
    "collect_email",
    "collect_phone",
    "collect_experience",
    "collect_position",
    "collect_location",
    "collect_techstack",
    "technical_questions",
    "farewell"
]

# Stage Labels for UI
STAGE_LABELS = {
    "greeting": "Greeting Candidate",
    "collect_name": "Collecting Full Name",
    "collect_email": "Collecting Email Address",
    "collect_phone": "Collecting Phone Number",
    "collect_experience": "Collecting Years of Experience",
    "collect_position": "Collecting Desired Position",
    "collect_location": "Collecting Current Location",
    "collect_techstack": "Collecting Tech Stack",
    "technical_questions": "Generating Technical Questions",
    "farewell": "Farewell"
}

# UI Colors (Tailwind-like Palette)
COLORS = {
    "primary": "#3b82f6",     # Blue 500
    "secondary": "#0f172a",   # Navy 900
    "success": "#22c55e",     # Green 500
    "background": "#f8fafc",   # slate 50
    "text": "#1e293b",        # slate 800
    "sidebar_text": "#94a3b8", # slate 400
}
