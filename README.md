# AI Resume Analyzer – Validation and Retry

## 1. Project Overview

This project demonstrates structured resume information extraction using the Google Gemini API, Pydantic validation, and an automatic retry mechanism.

The application extracts candidate information from resume text, validates the generated JSON response, and sends validation errors back to the LLM for correction.

If validation fails, the application retries the extraction up to a maximum of three attempts.

## 2. Project Objectives

- Create a Pydantic model named `ResumeData` with appropriate types and constraints.
- Restrict `years_of_experience` to values between 0 and 50.
- Ensure the `skills` list contains at least one item.
- Parse LLM output using `model_validate_json()`.
- Catch Pydantic validation errors.
- Send validation errors and previous output back to Gemini.
- Retry failed validation up to 3 times.
- Return a clear failure object if all attempts fail.
- Test using one messy resume and one empty resume.
- Log every extraction attempt with input and output token usage.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Google Gemini API | Resume information extraction |
| Google GenAI SDK | Gemini API integration |
| Pydantic | Data validation |
| python-dotenv | Environment variable management |
| JSON | Structured LLM responses |
| JSONL | Attempt and token usage logging |

## 4. Project Structure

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
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
├── test_model.py
└── README.md
```

Note: `.env`, `.venv`, and generated JSONL logs are excluded from GitHub using `.gitignore`. The output log file is generated locally when the application runs.

## 5. Pydantic Validation Rules

The `ResumeData` model validates the following fields:

| Field | Data Type | Validation |
|---|---|---|
| candidate_name | String | Minimum 2 characters |
| skills | List of strings | Minimum 1 item |
| years_of_experience | Float or None | Between 0 and 50 when numeric |
| education | List of strings | List format |
| strengths | List of strings | List format |
| gaps | List of strings | List format |

### Additional validation configuration

- Extra fields are forbidden.
- Leading and trailing whitespace is stripped.
- Experience values outside the permitted range are rejected.
- `null` is allowed for experience when the value cannot be represented within the permitted range without changing the original resume fact.

## 6. Validation and Retry Workflow

1. Read the resume text from the input file.
2. Check whether the resume is empty.
3. Send non-empty resume text to Gemini.
4. Receive structured JSON output.
5. Validate the response using Pydantic's `model_validate_json()`.
6. If validation fails, capture the validation error.
7. Send the previous JSON response and validation feedback back to Gemini.
8. Request corrected JSON output.
9. Retry up to a maximum of three attempts.
10. Return validated data when successful.
11. Return a clear failure object if all attempts fail.

## 7. Test Cases and Results

### Test Case 1: Messy Resume

**Input file:** `data/messy_resume.txt`

The sample resume contains an experience value of 55 years, which violates the Pydantic constraint of 0–50 years.

#### Execution results

| Attempt | Status | Total Tokens |
|---|---|---:|
| Attempt 1 | Validation Error | 346 |
| Attempt 2 | Success | 730 |
| **Total** | **Successful after retry** | **1,076** |

#### Attempt 1 – Validation Error

Gemini initially returned:

```json
{
  "years_of_experience": "55 years"
}
```

Pydantic rejected the response because the value was a string instead of a valid number.

#### Attempt 2 – Successful Validation

The validation error was sent back to Gemini.

Gemini returned corrected JSON with:

```json
{
  "years_of_experience": null,
  "gaps": []
}
```

Pydantic successfully validated the corrected response.

**Final result:** Successful extraction after 2 attempts.

### Test Case 2: Empty Resume

**Input file:** `data/empty_resume.txt`

#### Execution results

- Empty input detected.
- Gemini API call skipped.
- Clear failure object returned.
- No unnecessary API request made.
- Token usage: 0.

Expected failure response:

```json
{
  "status": "failed",
  "attempts": 0,
  "error": "Resume is empty. Extraction skipped."
}
```

## 8. Token Usage Summary

| Metric | Tokens |
|---|---:|
| Attempt 1 – Input and Output | 346 |
| Attempt 2 – Input and Output | 730 |
| **Total Token Usage** | **1,076** |

Token usage is obtained from Gemini response metadata and recorded for each successful API response.

## 9. Logging

Every extraction attempt is recorded in:

`outputs/validation_logs.jsonl`

Each log record contains:

- Timestamp
- Resume filename
- Attempt number
- Attempt status
- Input token count
- Output token count
- Total token count
- Validation or API error message

Supported statuses include:

- `success`
- `validation_error`
- `api_error`
- `skipped`

The logs help track validation failures, retry behaviour, API errors, and token consumption.

## 10. Installation and Execution

### Step 1: Clone the repository

```powershell
git clone https://github.com/kalyanasundar66/Week4-Day4-SecondHalf-Task1-Validation-and-Retry.git
cd Week4-Day4-SecondHalf-Task1-Validation-and-Retry
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

```text
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your own API key.

**Security:** Never commit your actual API key or `.env` file to GitHub.

### Step 6: Run the application

```powershell
python main.py
```

### Step 7: Inspect execution logs

```powershell
Get-Content outputs\validation_logs.jsonl
```

## 11. Key Learnings

1. Pydantic provides reliable validation for structured LLM outputs.
2. LLM responses may contain incorrect data types or values outside permitted constraints.
3. Sending validation errors back to an LLM can improve subsequent responses.
4. Retry limits prevent uncontrolled repeated validation attempts.
5. Token usage logging helps measure the cost of LLM extraction and retry workflows.
6. Empty input should be handled before making unnecessary API calls.

## 12. Conclusion

The project successfully demonstrates structured LLM output validation, error feedback, automatic retry, and token usage logging using Google Gemini and Pydantic.

The messy resume passed validation on the second attempt after the initial validation error. The empty resume was detected and handled without an unnecessary API call.

The implementation demonstrates the practical application of Pydantic validation, retry with feedback, and structured output handling in an AI-powered resume extraction workflow.

## GitHub Repository

[Week4-Day4-SecondHalf-Task1-Validation-and-Retry](https://github.com/kalyanasundar66/Week4-Day4-SecondHalf-Task1-Validation-and-Retry)