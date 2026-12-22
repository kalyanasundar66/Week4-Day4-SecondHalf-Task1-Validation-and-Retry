
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from src.models import ResumeData
from src.logger import log_attempt


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

MAX_ATTEMPTS = 3


# --------------------------------------------------
# RESUME EXTRACTION AND VALIDATION
# --------------------------------------------------

def extract_resume_data(resume_text: str, filename: str):
    """
    Extract resume information using Gemini.

    Validate the JSON response using Pydantic.
    Retry up to 3 times when validation fails.
    Send validation feedback to Gemini for correction.
    Handle API errors separately from validation errors.
    """

    # Step 1: Check empty resume

    if not resume_text or not resume_text.strip():

        error_message = "Resume is empty. Extraction skipped."

        log_attempt(
            filename=filename,
            attempt=0,
            status="skipped",
            error=error_message
        )

        return {
            "status": "failed",
            "attempts": 0,
            "error": error_message
        }

    # Step 2: Check API key

    if not API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Check your .env file."
        )

    client = genai.Client(api_key=API_KEY)

    # Step 3: Initial extraction prompt

    prompt = f"""
You are an AI resume information extraction assistant.

Extract the following fields from the resume:

1. candidate_name
2. skills
3. years_of_experience
4. education
5. strengths
6. gaps

Return ONLY valid JSON.

Follow these initial extraction rules:

- Extract information accurately.
- Do not invent information.
- Extract years_of_experience as a JSON number, not a string.
- Do not include words such as "years" in the numeric value.
- Preserve the exact numerical experience value.
- Do not cap or modify experience values.
- If the resume states 55 years, return the number 55.
- Return all list fields as JSON arrays.
- Use [] for empty list fields.
- Skills must contain at least one item.
- List fields must be JSON arrays.
- Do not include Markdown or explanations.

Resume:
{resume_text}
"""

    # Track API errors and validation errors separately

    last_error = None
    previous_output = None
    validation_feedback = None

    # Step 4: Retry loop

    for attempt in range(1, MAX_ATTEMPTS + 1):

        current_prompt = prompt

        # Step 5: Add feedback only after Pydantic validation fails

        if validation_feedback is not None:

            current_prompt += f"""

Your previous JSON response failed Pydantic validation.

Previous JSON response:
{previous_output}

Pydantic validation errors:
{validation_feedback}

Correct ALL validation errors.

STRICT CORRECTION RULES:

1. years_of_experience must be a JSON number or null.
2. years_of_experience must be between 0 and 50.
3. If the resume explicitly states an experience value
   greater than 50, return null.
4. Never change 55 to 50.
5. skills must always be a JSON array.
6. education must always be a JSON array.
7. strengths must always be a JSON array.
8. gaps must always be a JSON array.
9. Use [] for empty list fields.
10. Never use null for list fields.
11. Do not invent missing information.
12. Return ONLY corrected JSON.

"""

        try:

            # Step 6: Call Gemini API

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=current_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )

            response_text = response.text or ""

            # Step 7: Capture token usage

            usage = response.usage_metadata

            input_tokens = (
                getattr(usage, "prompt_token_count", 0) or 0
            ) if usage else 0

            output_tokens = (
                (
                    getattr(usage, "candidates_token_count", 0) or 0
                )
                +
                (
                    getattr(usage, "thoughts_token_count", 0) or 0
                )
            ) if usage else 0

            # Step 8: Validate JSON using Pydantic

            try:

                resume_data = ResumeData.model_validate_json(
                    response_text
                )

                # Validation successful

                log_attempt(
                    filename=filename,
                    attempt=attempt,
                    status="success",
                    input_tokens=input_tokens,
                    output_tokens=output_tokens
                )

                return {
                    "status": "success",
                    "attempts": attempt,
                    "data": resume_data.model_dump()
                }

            except ValidationError as error:

                # Validation failed: prepare feedback for next attempt

                last_error = validation_feedback = str(error)
                previous_output = response_text

                log_attempt(
                    filename=filename,
                    attempt=attempt,
                    status="validation_error",
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    error=last_error
                )

        except Exception as error:

            # Step 9: Handle Gemini API errors separately

            last_error = str(error)

            log_attempt(
                filename=filename,
                attempt=attempt,
                status="api_error",
                input_tokens=0,
                output_tokens=0,
                error=last_error
            )

            # Stop immediately for non-transient configuration errors.

            error_text = str(error).lower()

            if any(
                keyword in error_text
                for keyword in [
                    "api key",
                    "permission_denied",
                    "unauthenticated",
                    "invalid_argument",
                    "not_found"
                ]
            ):
                break

            # Transient errors can use the remaining attempts.

            continue

    # Step 10: All attempts failed

    return {
        "status": "failed",
        "attempts": attempt,
        "error": last_error
    }
