"""
Purpose: Core chatbot logic for candidate screening using Google Gemini.
"""

from google import genai
from google.genai import types
from typing import Dict, List, Optional
import time

from config import (
    GEMINI_API_KEY, 
    MODEL_NAME, 
    GENERATION_CONFIG, 
    CONVERSATION_STAGES,
    EXIT_KEYWORDS
)
from prompts import (
    SYSTEM_PROMPT, 
    get_context_prompt, 
    get_tech_questions_prompt,
    get_farewell_prompt
)
from utils import (
    sanitize_input, 
    is_exit_keyword, 
    validate_email,
    validate_phone, 
    extract_name,
    extract_tech_stack,
    extract_positions,
    get_stage_progress
)

# Configure the SDK
# Client will be instantiated per-session in TalentScoutChatbot

class TalentScoutChatbot:
    """
    Main controller for the TalentScout Hiring Assistant.
    Maintains state and coordinates conversation flow.
    """
    
    def __init__(self):
        """
        Initialize the chatbot with the generative model and session state.
        """
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.generate_config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=GENERATION_CONFIG.get("temperature"),
            top_p=GENERATION_CONFIG.get("top_p"),
            top_k=GENERATION_CONFIG.get("top_k"),
            max_output_tokens=GENERATION_CONFIG.get("max_output_tokens")
        )
        self.chat_session = self.client.chats.create(
            model=MODEL_NAME,
            config=self.generate_config
        )
        self.candidate_data = {
            "name": None,
            "email": None,
            "phone": None,
            "experience": None,
            "position": None,
            "location": None,
            "tech_stack": [],
            "sentiment": "Professional",
            "language": "English"
        }
        self.current_stage = "greeting"
        self.tech_stack_list = []
        self.questions_generated = False
        self.is_ended = False
        self.last_validation_error = None

    def chat(self, user_message: str) -> str:
        """
        Processes user input and returns the AI's response.
        Maintains the state machine of the screening process.
        """
        # 1. Sanitize and check for exit
        user_message = sanitize_input(user_message)
        
        if is_exit_keyword(user_message):
            self.current_stage = "farewell"
            self.is_ended = True
            return self._get_farewell_response()
            
        # 2. Extract metadata (Sentiment/Language) - Bonus requirement
        self._analyze_metadata(user_message)
            
        # 3. Extract information based on current stage
        self._extract_candidate_info(user_message)
        
        # 3. Build context-aware prompt
        full_prompt = get_context_prompt(self.current_stage, self.candidate_data, self.last_validation_error)
        full_prompt += f"\n\nCandidate: {user_message}"
        
        # 4. Get response from Gemini with Retry Logic
        try:
            response = self._safe_send_message(full_prompt)
            assistant_text = response.text
            
            # 5. Advance stage if information was successfully collected
            self._advance_stage()
            
            return assistant_text
            
        except Exception as e:
            # log the detailed error to the console for developers
            print(f"CRITICAL Gemini API Error ({MODEL_NAME}): {str(e)}")
            if "429" in str(e):
                return "I'm receiving too many requests right now. Please wait a few seconds and try again. (Rate Limit)"
            return "I'm having a bit of trouble connecting to our systems. Could you please repeat that? (Technical Issue)"

    def _extract_candidate_info(self, user_message: str):
        """
        Uses simple logic to store data. 
        Note: The LLM is the primary validator in the chat loop, 
        but we capture the raw response for the database.
        Sets self.last_validation_error if input format is explicitly wrong.
        """
        stage = self.current_stage
        self.last_validation_error = None
        
        if stage == "collect_name":
            extracted_name = extract_name(user_message)
            if extracted_name:
                self.candidate_data["name"] = extracted_name
            else:
                self.last_validation_error = "Please provide your actual full name. I didn't quite catch it."
                
        elif stage == "collect_email":
            if validate_email(user_message):
                self.candidate_data["email"] = user_message.strip().lower()
            else:
                self.last_validation_error = "The provided email format is invalid. Please ask for their email address again."
                
        elif stage == "collect_phone":
            if validate_phone(user_message):
                self.candidate_data["phone"] = user_message.strip()
            else:
                self.last_validation_error = "The provided phone number is invalid. Please ask for their phone number again."
                
        elif stage == "collect_experience":
            # Extract number if present
            digits = "".join(filter(str.isdigit, user_message))
            if digits:
                self.candidate_data["experience"] = digits
            else:
                self.last_validation_error = "The years of experience must contain a numeric value. Please ask for their numeric years of experience again."
                
        elif stage == "collect_position":
            positions = extract_positions(user_message)
            if positions:
                self.candidate_data["position"] = ", ".join(positions)
                
        elif stage == "collect_location":
            if len(user_message) > 2:
                self.candidate_data["location"] = user_message.strip().title()
                
        elif stage == "collect_techstack":
            extracted = extract_tech_stack(user_message)
            if extracted:
                self.tech_stack_list.extend(extracted)
                # Remove duplicates while preserving order
                self.tech_stack_list = list(dict.fromkeys(self.tech_stack_list))
                self.candidate_data["tech_stack"] = self.tech_stack_list

    def _advance_stage(self):
        """
        Moves to the next stage in the CONVERSATION_STAGES list.
        """
        stages = CONVERSATION_STAGES
        current_index = stages.index(self.current_stage)
        
        # Logic to decide when to move forward
        should_advance = False
        
        if self.current_stage == "greeting":
            should_advance = True # Move after first greeting
        elif self.current_stage == "collect_name" and self.candidate_data["name"]:
            should_advance = True
        elif self.current_stage == "collect_email" and self.candidate_data["email"]:
            should_advance = True
        elif self.current_stage == "collect_phone" and self.candidate_data["phone"]:
            should_advance = True
        elif self.current_stage == "collect_experience" and self.candidate_data["experience"]:
            should_advance = True
        elif self.current_stage == "collect_position" and self.candidate_data["position"]:
            should_advance = True
        elif self.current_stage == "collect_location" and self.candidate_data["location"]:
            should_advance = True
        elif self.current_stage == "collect_techstack" and self.candidate_data["tech_stack"]:
            should_advance = True
        elif self.current_stage == "technical_questions" and self.questions_generated:
            should_advance = True
            self.is_ended = True # End of the road
            
        if should_advance and current_index < len(stages) - 1:
            self.current_stage = stages[current_index + 1]

    def generate_tech_questions(self) -> str:
        """
        Generates a set of technical questions based on the collected tech stack.
        """
        if not self.tech_stack_list:
            return "Could you tell me a bit more about the technical tools or languages you are most comfortable with?"
            
        prompt = get_tech_questions_prompt(
            self.tech_stack_list,
            self.candidate_data.get("experience", "some"),
            self.candidate_data.get("position", "the role")
        )
        
        try:
            # Use candidate-specific generation with Retry Logic
            response = self._safe_generate(prompt)
            self.questions_generated = True
            
            # Transition to farewell
            self.current_stage = "farewell"
            self.is_ended = True
            
            return response.text
        except Exception as e:
            print(f"Question Generation Error: {str(e)}")
            return "I'm having trouble generating technical questions at the moment. But don't worry, our team will review your profile!"

    def _get_farewell_response(self) -> str:
        """
        Concludes the chat gracefully.
        """
        prompt = get_farewell_prompt(self.candidate_data)
        try:
            response = self._safe_generate(prompt)
            return response.text
        except Exception as e:
            print(f"Farewell Generation Error: {str(e)}")
            name = self.candidate_data.get("name") or "there"
            return f"Thank you, {name}! We have all your information. The TalentScout team will be in touch within 3-5 business days. Have a wonderful day!"

    def get_progress(self) -> int:
        """
        Returns the current progress percentage.
        """
        return get_stage_progress(self.current_stage)

    def _analyze_metadata(self, user_text: str):
        """
        Analyzes the user's text for sentiment and language detection (Bonus feature).
        Updates candidate_data for UI recording and recruiter review.
        """
        if not user_text or len(user_text) < 3: return
        
        # Lightweight metadata extraction prompt
        prompt = f"Analyze the candidate message: '{user_text}'. Return EXACTLY in this format: SENTIMENT: [One word], LANGUAGE: [Language Name]"
        try:
            # We use a very low temperature and max_retries=1 for metadata to save on quota/time
            response = self._safe_generate(
                prompt, 
                config=types.GenerateContentConfig(temperature=0.1, max_output_tokens=30),
                max_retries=1
            )
            text = response.text.strip()
            if "SENTIMENT:" in text:
                self.candidate_data["sentiment"] = text.split("SENTIMENT:")[1].split(",")[0].strip()
            if "LANGUAGE:" in text:
                self.candidate_data["language"] = text.split("LANGUAGE:")[1].strip()
        except:
            pass

    def _safe_generate(self, prompt, config=None, max_retries=2):
        """Helper to call generate_content with simple backoff for rate limits."""
        for i in range(max_retries + 1):
            try:
                return self.client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt,
                    config=config or self.generate_config
                )
            except Exception as e:
                if "429" in str(e) and i < max_retries:
                    time.sleep(2 * (i + 1))
                    continue
                raise e

    def _safe_send_message(self, prompt, max_retries=2):
        """Helper to call chat_session.send_message with simple backoff for rate limits."""
        for i in range(max_retries + 1):
            try:
                return self.chat_session.send_message(prompt)
            except Exception as e:
                if "429" in str(e) and i < max_retries:
                    time.sleep(2 * (i + 1))
                    continue
                raise e

    def reset(self):
        """
        Resets the entire session.
        """
        self.__init__()
