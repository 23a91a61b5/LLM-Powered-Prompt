# LLM-Powered Prompt Router for Intent Classification

This Python application intelligently routes user requests to specialized AI personas (Code Expert, Data Analyst, Writing Coach, and Career Advisor) based on intent classification.

## Core Features
- **Two-Step LLM Process**:
  1. Classifies the intent of the user message into one of four categories (or "unclear").
  2. Routes the message to the corresponding optimized expert system prompt to generate a tailored response.
- **Robust Parsing**: Built to handle malformed LLM outputs gracefully, automatically falling back to an "unclear" intent flow that requests user clarification instead of guessing.
- **Observability**: Automatically logs every classification and response (including confidence scores and timestamps) to `route_log.jsonl`.
- **Stretch Goals Included**:
  - **Confidence Threshold**: Any classification under `0.7` confidence is treated as unclear.
  - **Manual Override**: Users can bypass the classifier using prefixes like `@code`, `@data`, `@writing`, `@career` (e.g., `@code how do I sort a list python?`). 

## Prerequisites
- Python 3.10+
- Or Docker installed

## Setup & Running Locally (Python)

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   Set your `OPENAI_API_KEY` in the environment. You can copy `.env.example` to `.env` and fill it in:
   ```bash
   cp .env.example .env
   ```

3. **Running the Application**
   You can run the interactive CLI:
   ```bash
   python -m app.main --interactive
   ```
   Or send a single message:
   ```bash
   python -m app.main --message "How do I sort a list in Python?"
   ```

## Running with Docker

1. **Build and Run the Container**
   ```bash
   docker-compose build
   docker-compose run --rm prompt-router
   ```
   The interactive CLI will start inside the container. The `route_log.jsonl` is mapped as a volume, so your chat logs will persist to your local directory.

## Testing / Evaluation

To generate the required `route_log.jsonl` with 15+ test cases without using real API credits, you can run the mock script:

```bash
python test_mock.py
```

This will run predetermined inputs against a mocked LLM to verify routing logic, edge cases (ambiguous prompts), and malformed JSON resilience.

## Architecture
- `app/main.py`: CLI entrypoint.
- `app/router.py`: Contains `classify_intent` and `route_and_respond` logic. Handles the OpenAI API calls and data extraction.
- `app/prompts.py`: Defines the distinct personas (`SYSTEM_PROMPTS`).
- `test_mock.py`: End-to-end verification script for the requirement suite.
