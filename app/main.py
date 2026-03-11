import os
import argparse
from dotenv import load_dotenv
from openai import OpenAI

from app.router import classify_intent, route_and_respond

def main():
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Warning: OPENAI_API_KEY is not set. API calls will fail unless mocked.")
        
    client = OpenAI(api_key=api_key)

    parser = argparse.ArgumentParser(description="LLM-Powered Prompt Router Interface")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive CLI mode")
    parser.add_argument("--message", type=str, help="A single message to process")
    
    args = parser.parse_args()
    
    if args.interactive:
        print("Starting interactive Prompt Router. Type 'exit' or 'quit' to close.")
        print("You can also use '@code', '@data', '@writing', or '@career' prefixes for manual override.")
        while True:
            try:
                user_msg = input("\nUser> ")
                if user_msg.lower() in ['exit', 'quit']:
                    break
                if not user_msg.strip():
                    continue
                
                intent_data = classify_intent(user_msg, client)
                print(f"[{intent_data['intent'].upper()} (confidence: {intent_data['confidence']})]")
                
                response = route_and_respond(user_msg, intent_data, client)
                print(f"\nRouter> {response}")
                
            except KeyboardInterrupt:
                break
            except EOFError:
                break
    elif args.message:
        intent_data = classify_intent(args.message, client)
        print(f"Classification: {intent_data}")
        response = route_and_respond(args.message, intent_data, client)
        print(f"Response: {response}")
    else:
        print("Please provide a --message or use --interactive. Use -h for help.")

if __name__ == "__main__":
    main()
