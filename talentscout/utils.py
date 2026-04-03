"""
Purpose: Provide helper functions for validation, data parsing, and UI formatting.
"""

import re
from typing import Dict, List
from config import EXIT_KEYWORDS

# FIX 1: Known technology casing lookup table
TECH_CASING = {
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "reactjs": "React.js",
    "react.js": "React.js",
    "react": "React",
    "graphql": "GraphQL",
    "restapi": "REST API",
    "rest api": "REST API",
    "firebase": "Firebase",
    "flutter": "Flutter",
    "dart": "Dart",
    "django": "Django",
    "fastapi": "FastAPI",
    "vuejs": "Vue.js",
    "vue.js": "Vue.js",
    "aws": "AWS",
    "gcp": "GCP",
    "html": "HTML",
    "css": "CSS",
    "sql": "SQL",
    "nosql": "NoSQL",
    "redis": "Redis",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "Scikit-learn",
    "opencv": "OpenCV",
    "ios": "iOS",
    "macos": "macOS",
}

def smart_case(tech: str) -> str:
    """
    Returns the correctly-cased technology name using a lookup dictionary.
    Falls back to .title() if not found in the known dictionary.
    """
    return TECH_CASING.get(tech.lower().strip(), tech.strip().title())

def validate_email(email: str) -> bool:
    """
    Standard email verification using regular expression.
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    """
    Accepts several formats: 10 digit, with country code (+), spaces, or dashes.
    """
    # Remove common separators
    clean_phone = re.sub(r'[\s\-().]+', '', phone.strip())
    
    # Check if starts with + and has 11-15 digits or is a 10-12 digit number
    if clean_phone.startswith('+'):
        return 11 <= len(clean_phone) <= 16 and clean_phone[1:].isdigit()
    
    return 10 <= len(clean_phone) <= 13 and clean_phone.isdigit()

def extract_name(text: str) -> str:
    """
    Attempts to extract a clean name from text, removing typical conversational prefixes.
    Returns the name if valid, or empty string if it appears to just be greetings/gibberish.
    """
    text = text.strip()
    lower_text = text.lower()
    
    # Strip conversational prefixes
    prefixes = ["hi, i am ", "hi i am ", "my name is ", "i am ", "i'm ", "hello, i'm ", "hello, my name is ", "hello i am ", "hello "]
    for prefix in prefixes:
        if lower_text.startswith(prefix):
            text = text[len(prefix):].strip()
            lower_text = text.lower()
            break
            
    # Check against pure greeting words
    stop_words = {"hi", "hello", "hey", "umm", "uh", "yes", "no", "ok", "okay", "sure", "yep", "yeah"}
    if lower_text in stop_words or len(lower_text) < 2:
        return ""
        
    # Basic validation — support Unicode letters for international names (José, Müller, etc.)
    if not re.match(r"^[^\d!@#$%^&*()+=\[\]{};:\"<>?,/\\|`~]+$", text, re.UNICODE):
        return ""
        
    # Return cleaned name up to 5 words max (some international names are long)
    words = text.split()
    if len(words) > 5:
        return ""
        
    return text.title()

def extract_positions(text: str) -> List[str]:
    """
    Parses comma, slash, 'and', '&' or newline separated values for position(s).
    """
    delimiters = [",", "/", " and ", " & ", "\n"]
    combined_pattern = "|".join(map(re.escape, delimiters))
    
    items = re.split(combined_pattern, text, flags=re.IGNORECASE)
    return [item.strip().title() for item in items if item.strip()]

def extract_tech_stack(text: str) -> List[str]:
    """
    Parses comma, slash, 'and', '&' or newline separated values.
    """
    # Standardize separators to commas
    delimiters = [",", "/", " and ", " & ", "\n"]
    combined_pattern = "|".join(map(re.escape, delimiters))
    
    items = re.split(combined_pattern, text, flags=re.IGNORECASE)
    
    tech_list = []
    for item in items:
        cleaned = smart_case(item)
        if cleaned and cleaned not in tech_list:
            tech_list.append(cleaned)

    return tech_list

def is_exit_keyword(text: str) -> bool:
    """
    Checks if user wants to end the session by strictly matching exit keywords.
    """
    clean_text = text.lower().strip()
    
    # Check exact word match
    if clean_text in EXIT_KEYWORDS:
        return True
    
    # Handle phrases like "i want to exit", "please stop", "done with this"
    exit_phrases = [
        "exit", "quit", "done", "stop", "bye", "goodbye", 
        "i want to exit", "i want to quit", "please stop", 
        "i am done", "that is all", "nothing else"
    ]
    
    if any(phrase == clean_text for phrase in exit_phrases):
        return True
        
    # Substring match with word boundaries and short length to avoid false positives
    if len(clean_text) < 20:
        for k in EXIT_KEYWORDS:
            if re.search(rf'\b{re.escape(k)}\b', clean_text):
                return True
                
    return False

def get_stage_progress(stage: str) -> int:
    """
    Maps each stage to a percentage 0-100.
    """
    progress_map = {
        "greeting": 0,
        "collect_name": 10,
        "collect_email": 20,
        "collect_phone": 30,
        "collect_experience": 40,
        "collect_position": 50,
        "collect_location": 60,
        "collect_techstack": 70,
        "technical_questions": 85,
        "farewell": 100
    }
    return progress_map.get(stage, 0)

def format_candidate_summary(data: Dict) -> str:
    """
    Returns a markdown-formatted summary of collected data.
    """
    fields = {
        "Name": data.get("name"),
        "Email": data.get("email"),
        "Phone": data.get("phone"),
        "Experience": data.get("experience"),
        "Position": data.get("position"),
        "Location": data.get("location"),
        "Tech Stack": ", ".join(data.get("tech_stack", [])) if data.get("tech_stack") else None
    }
    
    markdown = "### Candidate Summary\n\n"
    for label, value in fields.items():
        val_str = f"**{value}**" if value else "*Not collected yet*"
        markdown += f"- **{label}**: {val_str}\n"
        
    return markdown

def sanitize_input(text: str) -> str:
    """
    Clips leading/trailing whitespace, removes control characters, and truncates.
    """
    # Remove control characters and null bytes
    text = "".join(ch for ch in text if ord(ch) >= 32 or ch == '\n' or ch == '\r')
    return text.strip()[:1000]
