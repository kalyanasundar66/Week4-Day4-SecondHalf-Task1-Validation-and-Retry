# AI Resume Analyzer – Validation and Retry

## Project Overview

This project demonstrates structured resume information extraction using Google Gemini, Pydantic validation, and an automatic retry mechanism.

The application extracts candidate information from resume text, validates the generated JSON, and sends validation errors back to the LLM for correction.

## Objectives

- Create a Pydantic model named `ResumeData`.
- Validate extracted resume information using `model_validate_json()`.
- Enforce experience constraints between 0 and 50 years.
- Ensure the skills list is not empty.
- Retry failed validation up to 3 times.
- Send validation feedback to the LLM.
- Log every extraction attempt and token usage.
- Handle empty resume files gracefully.

## Technologies Used

- Python 3
- Google Gemini API
- Google GenAI SDK
- Pydantic
- python-dotenv
- JSON / JSONL

## Project Structure

```text
Validation and Retry/
│
├── data/
│   ├── messy_resume.txt
│   └── empty_resume.txt
│
├── outputs/
│   └── validation_logs.jsonl
│
├── src/
│   ├── __init__.py
│   ├── extractor.py
│   ├── logger.py
│   └── models.py
│
├── .env
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
├── test_model.py
└── README.md
```

## Pydantic Validation Rules

The `ResumeData` model validates the following fields:

| Field | Type | Validation |
|---|---|---|
| candidate_name | String | Minimum 2 characters |
| skills | List of strings | At least 1 item |
| years_of_experience | Float or None | Between 0 and 50 |
| education | List of strings | List format |
| strengths | List of strings | List format |
| gaps | List of strings | List format |

Additional configuration:
- Extra fields are forbidden.
- Leading and trailing whitespace is stripped.

## Validation and Retry Workflow

1. Read the resume text.
2. Send the resume to Gemini.
3. Receive structured JSON output.
4. Validate the JSON using Pydantic's `model_validate_json()`.
5. If validation fails, capture the Pydantic error.
6. Send the previous JSON and validation feedback to Gemini.
7. Retry up to 3 attempts.
8. Return validated data or a clear failure object.

## Test Cases and Results

### Test 1: Messy Resume

Input contains an experience value of 55 years, which violates the model constraint.

| Attempt | Result | Total Tokens |
|---|---|---:|
| 1 | Validation error | 346 |
| 2 | Success | 730 |

**Final result:** Successful extraction after 2 attempts.

The corrected response represents the out-of-range experience value as `null` rather than changing the original value to 50.

### Test 2: Empty Resume

Input file: `empty_resume.txt`

Result:
- Empty input detected.
- Gemini API call skipped.
- Clear failure message returned.
- Token usage: 0.

### Token Usage Summary

| Metric | Tokens |
|---|---:|
| Attempt 1 | 346 |
| Attempt 2 | 730 |
| Total | 1,076 |

## Logging

Every attempt is recorded in:

`outputs/validation_logs.jsonl`

Each record contains:
- Timestamp
- Filename
- Attempt number
- Status
- Input token count
- Output token count
- Total token count
- Validation or API error

## How to Run

### 1. Create and activate virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

```text
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 4. Run the application

```powershell
python main.py
```

### 5. Inspect logs

```powershell
Get-Content outputs\validation_logs.jsonl
```

## Key Learnings

1. Pydantic provides reliable validation for structured LLM outputs.
2. LLM responses can contain incorrect data types or values outside permitted constraints.
3. Sending validation errors back to the LLM can improve subsequent responses.
4. Retry limits prevent uncontrolled repeated API calls.
5. Token logging helps measure the cost of validation and retry workflows.

## Conclusion

The project successfully demonstrates structured output validation, error feedback, automatic retry, and token usage logging using Gemini and Pydantic.

The messy resume passed validation on the second attempt, while the empty resume was handled without an unnecessary API call.