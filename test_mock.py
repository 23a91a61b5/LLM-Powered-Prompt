import json
import logging
from unittest.mock import MagicMock

from app.router import classify_intent, route_and_respond

# Set up logging
logging.basicConfig(level=logging.INFO)

test_messages = [
    # General queries (clear intents)
    ("how do i sort a list of objects in python?", "code"),
    ("explain this sql query for me", "code"),
    ("This paragraph sounds awkward, can you help me fix it?", "writing"),
    ("I'm preparing for a job interview, any tips?", "career"),
    ("what's the average of these numbers: 12, 45, 23, 67, 34", "data"),
    ("Help me make this better.", "writing"), # Borderline but mock as writing for this test
    # Ambiguous or edge cases
    ("I need to write a function that takes a user id and returns their profile, but also i need help with my resume.", "unclear"), # low confidence mock
    ("hey", "unclear"),
    ("Can you write me a poem about clouds?", "unclear"),
    ("Rewrite this sentence to be more professional.", "writing"),
    ("I'm not sure what to do with my career.", "career"),
    ("what is a pivot table", "data"),
    ("fxi thsi bug pls: for i in range(10) print(i)", "code"),
    ("How do I structure a cover letter?", "career"),
    ("My boss says my writing is too verbose.", "writing"),
    # Test for malformed JSON fallback response
    ("produce invalid json", "invalid"),
]

def mock_llm_response(message: str, expected_intent: str) -> MagicMock:
    """Creates a mock OpenAI client responding appropriately to the test cases."""
    mock_client = MagicMock()
    
    def chat_completions_create(*args, **kwargs):
        messages = kwargs.get('messages', [])
        is_classification = kwargs.get('response_format', {}).get('type') == 'json_object'
        
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        
        if is_classification:
            if message == "produce invalid json":
                # Simulated unparseable JSON to test resilient JSON parsing requirement
                mock_response.choices[0].message.content = "This is not JSON at all."
            elif expected_intent == "unclear" and message != "hey":
                 # Simulate low confidence for mixed prompts
                 mock_response.choices[0].message.content = json.dumps({"intent": "career", "confidence": 0.4})
            elif message == "hey":
                 mock_response.choices[0].message.content = json.dumps({"intent": "unclear", "confidence": 1.0})
            else:
                 # Standard clear classification
                 mock_response.choices[0].message.content = json.dumps({"intent": expected_intent, "confidence": 0.95})
        else:
            # Standard generation output based on the system persona selected
            system_prompt = messages[0]['content'] if messages else ""
            if "programmer" in system_prompt:
                mock_response.choices[0].message.content = "```python\ndef example():\n    pass\n```"
            elif "data analyst" in system_prompt:
                mock_response.choices[0].message.content = "Statistically, this implies a correlation."
            elif "writing coach" in system_prompt:
                mock_response.choices[0].message.content = "Consider avoiding passive voice here."
            elif "career advisor" in system_prompt:
                mock_response.choices[0].message.content = "First, ask yourself what your long-term goals are."
            else:
                mock_response.choices[0].message.content = "I'm a default mocked response."
                
        return mock_response
        
    mock_client.chat.completions.create.side_effect = chat_completions_create
    return mock_client

def run_tests():
    print("Running Mocked Evaluation Tests...")
    for idx, (msg, expected_target) in enumerate(test_messages):
        client = mock_llm_response(msg, expected_target)
        print(f"\n[Test {idx+1}] User: '{msg}'")
        
        # 1. Classify
        intent_data = classify_intent(msg, client)
        print(f"Classified Data: {intent_data}")
        
        # 2. Respond (and log internally)
        response = route_and_respond(msg, intent_data, client)
        print(f"Final Response: '{response}'")

if __name__ == "__main__":
    run_tests()
