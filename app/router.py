import json
import logging
import os
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.prompts import SYSTEM_PROMPTS

LOG_FILE = "route_log.jsonl"

def classify_intent(message: str, client) -> dict:
    """
    Classifies the intent of the user message.
    Returns: {"intent": "...", "confidence": float}
    """
    # [STRETCH GOAL] Manual Override check
    overrides = {
        "@code": "code",
        "@data": "data",
        "@writing": "writing",
        "@career": "career"
    }
    for prefix, intent in overrides.items():
        if message.lower().startswith(prefix):
            return {"intent": intent, "confidence": 1.0}

    prompt = (
        "Your task is to classify the user's intent. Based on the user message below, "
        "choose one of the following labels: code, data, writing, career, unclear. "
        "Respond with a single JSON object containing two keys: 'intent' (the label you chose) "
        "and 'confidence' (a float from 0.0 to 1.0, representing your certainty). "
        "Do not provide any other text or explanation.\n\n"
        f"User message: {message}"
    )

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # default fast model
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" },
            temperature=0.0
        )
        
        json_output = response.choices[0].message.content
        intent_data = json.loads(json_output)
        
        # Ensure schema matches what we expect
        if "intent" not in intent_data or "confidence" not in intent_data:
            raise ValueError("Missing keys in JSON response")
            
        # Support stretch goal: Confidence threshold
        # If float parsing fails, this will throw a ValueError caught below
        confidence = float(intent_data["confidence"])
        if confidence < 0.7 and intent_data["intent"] != "unclear":
            logger.info(f"Confidence {confidence} is below threshold. Falling back to unclear.")
            return {"intent": "unclear", "confidence": confidence}

        # Ensure intent is valid
        if intent_data["intent"] not in ["code", "data", "writing", "career"]:
            intent_data["intent"] = "unclear"
            
        return {
            "intent": intent_data["intent"],
            "confidence": float(intent_data["confidence"])
        }

    except Exception as e:
        logger.error(f"Error during classification, defaulting to unclear. Error: {e}")
        return {"intent": "unclear", "confidence": 0.0}

def append_to_log(log_entry: dict):
    """Appends a valid JSON object as a line to route_log.jsonl."""
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        logger.error(f"Failed to log request: {e}")

def route_and_respond(message: str, intent_data: dict, client) -> str:
    """
    Given the classified intent, chooses the right agent proxy and returns a response.
    Logs the interaction.
    """
    intent = intent_data.get("intent", "unclear")
    confidence = intent_data.get("confidence", 0.0)
    
    final_response = ""
    
    if intent == "unclear":
        final_response = "I'm not quite sure what you need help with. Are you asking for help with coding, data analysis, writing, or career advice?"
    else:
        system_prompt = SYSTEM_PROMPTS.get(intent)
        if not system_prompt:
            # Fallback for safe programming
            final_response = "I'm sorry, I cannot process this request at the moment."
        else:
            try:
                # [STRETCH GOAL] Remove manual prefix if used
                clean_message = message
                for prefix in ["@code", "@data", "@writing", "@career"]:
                    if clean_message.lower().startswith(prefix):
                        clean_message = clean_message[len(prefix):].strip()

                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": clean_message}
                    ],
                    temperature=0.7
                )
                final_response = response.choices[0].message.content
            except Exception as e:
                logger.error(f"Error calling LLM for response generation: {e}")
                final_response = "I encountered an error while trying to generate a response. Please try again."

    # Log the interaction
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "intent": intent,
        "confidence": confidence,
        "user_message": message,
        "final_response": final_response
    }
    append_to_log(log_entry)
    
    return final_response
