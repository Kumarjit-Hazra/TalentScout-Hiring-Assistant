"""
Purpose: Provide functions for saving and loading candidate profiles.
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional

CANDIDATES_DIR = os.path.join(os.path.dirname(__file__), "data", "candidates")

def _get_file_path(email: str) -> str:
    """
    Generate a safe filename using a SHA-256 hash of the email and the date.
    """
    clean_email = email.lower().strip()
    email_hash = hashlib.sha256(clean_email.encode()).hexdigest()[:8]
    date_str = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(CANDIDATES_DIR, f"{email_hash}_{date_str}.json")

def save_candidate(data: Dict) -> Optional[str]:
    """
    Creates the data/candidates/ directory if missing and saves the candidate to JSON.
    """
    try:
        if not os.path.exists(CANDIDATES_DIR):
            os.makedirs(CANDIDATES_DIR, exist_ok=True)
            
        email = data.get("email")
        if not email:
            print("Error: Saving candidate requires an email.")
            return None
            
        # Add metadata
        data["saved_at"] = datetime.now().isoformat()
        
        file_path = _get_file_path(email)
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            
        return file_path
    except Exception as e:
        print(f"Error saving candidate: {str(e)}")
        return None

def load_candidate(email: str) -> Optional[Dict]:
    """
    Search data/candidates/ for a matching JSON file based on the email's hash.
    """
    try:
        # Since filename also includes a date, we search for files starting with the email hash
        clean_email = email.lower().strip()
        email_hash = hashlib.sha256(clean_email.encode()).hexdigest()[:8]
        
        if not os.path.exists(CANDIDATES_DIR):
            return None
            
        for filename in os.listdir(CANDIDATES_DIR):
            if filename.startswith(email_hash) and filename.endswith(".json"):
                with open(os.path.join(CANDIDATES_DIR, filename), "r", encoding="utf-8") as f:
                    return json.load(f)
                    
        return None
    except Exception as e:
        print(f"Error loading candidate: {str(e)}")
        return None

def get_all_candidates() -> List[Dict]:
    """
    Read all JSON candidate files from the storage folder.
    """
    try:
        candidates = []
        if not os.path.exists(CANDIDATES_DIR):
            return []
            
        for filename in os.listdir(CANDIDATES_DIR):
            if filename.endswith(".json") and filename != "package.json":
                with open(os.path.join(CANDIDATES_DIR, filename), "r", encoding="utf-8") as f:
                    candidates.append(json.load(f))
                    
        return candidates
    except Exception as e:
        print(f"Error retrieving all candidates: {str(e)}")
        return []
