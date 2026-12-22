# AI Resume Analyzer – Validation and Retry

## 1. Project Overview

This project demonstrates structured resume information extraction using the Google Gemini API, Pydantic validation, and an automatic retry mechanism.

The application extracts candidate information from resume text, validates the generated JSON response using Pydantic, and sends validation errors back to the LLM for correction.

If validation fails, the application retries the extraction up to a maximum of three attempts.

The application also handles temporary Gemini API errors separately from Pydantic validation errors, preventing API failures from being incorrectly treated as JSON validation failures.

The project records attempt status, validation errors, API errors, and token usage for monitoring and debugging.

## 2. Project Objectives

- Create a Pydantic model named `ResumeData` with appropriate types and constraints.
- Restrict `years_of_experience` to values between 0 and 50.
- Ensure the `skills` list contains at least one item.
- Parse LLM output using `model_validate_json()`.
- Catch Pydantic validation errors.
- Send validation errors and previous LLM output back to Gemini.
- Retry failed extraction attempts up to a maximum of three times.
- Handle API errors separately from validation errors.
- Return a clear failure object if all attempts fail.
- Test using one messy resume and one empty resume.
- Log every extraction attempt with input and output token usage when available.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Google Gemini API | Resume information extraction |
| Google GenAI SDK | Gemini API integration |
| Pydantic | Structured data validation |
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

**Note:** The `.env` file, virtual environment, and generated JSONL logs are excluded from GitHub using `.gitignore`. The output log is generated locally when the application runs.

## 5. Pydantic Validation Rules

The `ResumeData` model validates the following fields:

| Field | Data Type | Validation |
|---|---|---|
| candidate_name | String | Minimum 2 characters |
| skills | List of strings | At least 1 item |
| years_of_experience | Float or None | Between 0 and 50 when numeric |
| education | List of strings | Must be a list |
| strengths | List of strings | Must be a list |
| gaps | List of strings | Must be a list |

### Additional Validation Configuration

- Extra fields are forbidden.
- Leading and trailing whitespace is stripped.
- Experience values below 0 or above 50 are rejected.
- `null` is allowed for experience when the stated value is outside the permitted range.
- Empty skills lists are rejected.

## 6. Validation and Retry Workflow

1. Read resume text from the input file.
2. Check whether the resume is empty.
3. Skip extraction if the resume contains no text.
4. Send non-empty resume text to Gemini.
5. Receive structured JSON output.
6. Validate the JSON using Pydantic's `model_validate_json()`.
7. If validation fails, capture the Pydantic validation error.
8. Send the previous JSON response and validation error back to Gemini.
9. Ask Gemini to correct all validation errors.
10. Retry extraction up to a maximum of three attempts.
11. Handle Gemini API errors separately from Pydantic validation errors.
12. Retry temporary API failures using the original extraction prompt or the most recent applicable validation feedback.
13. Return validated resume information when successful.
14. Return a clear failure object if all attempts fail.

### API Error Handling

The application maintains separate variables for:

- `last_error`: Stores the most recent error, including API errors.
- `validation_feedback`: Stores only Pydantic validation errors.
- `previous_output`: Stores the previous LLM JSON response when validation fails.

This separation prevents temporary API errors, such as HTTP 503, from being incorrectly sent to Gemini as Pydantic validation feedback.

## 7. Test Cases and Execution Results

Two test cases were used to verify the application.

### Test Case 1: Messy Resume

**Input file:** `data/messy_resume.txt`

The sample resume contains an experience value of 55 years, which violates the Pydantic constraint of 0–50 years.

### Actual Execution Results

| Attempt | Status | Recorded Tokens |
|---|---|---:|
| Attempt 1 | Validation Error | 399 |
| Attempt 2 | API Error (503) | 0* |
| Attempt 3 | Success | 783 |
| **Total** | **Successful after retry** | **1,182** |

*The Gemini API returned a 503 response without token usage metadata. Therefore, token usage for this attempt was unavailable.*

### Attempt 1 – Validation Error

Pydantic rejected the LLM response because `years_of_experience` was 55, exceeding the maximum permitted value of 50.

```text
1 validation error for ResumeData
years_of_experience
Input should be less than or equal to 50
[type=less_than_equal, input_value=55, input_type=int]
```

The application captured the validation error and sent it back to Gemini for correction.

### Attempt 2 – Temporary API Error

During the second attempt, Gemini returned a 503 UNAVAILABLE response.

```text
503 UNAVAILABLE.
This model is currently experiencing high demand.
Spikes in demand are usually temporary.
Please try again later.
```

The application:

- Logged the API error.
- Kept API errors separate from Pydantic validation feedback.
- Did not incorrectly send the 503 error as a JSON validation error.
- Continued with the remaining retry attempt.

### Attempt 3 – Successful Validation

Gemini successfully returned corrected JSON, and Pydantic validated the response.

The experience value was returned as `null` because the original value of 55 was outside the permitted range.

**Final result:** Successful extraction after three attempts.

### Final Extracted Information

```json
{
    "status": "success",
    "attempts": 3,
    "data": {
        "candidate_name": "ARUN KUMAR",
        "skills": [
            "Python",
            "SQL",
            "FastAPI",
            "Machine Learning",
            "Git"
        ],
        "years_of_experience": null,
        "education": [
            "B.Tech Computer Science - ABC Engineering College"
        ],
        "strengths": [
            "Problem solving",
            "communication",
            "debugging"
        ],
        "gaps": []
    }
}
```

### Test Case 2: Empty Resume

**Input file:** `data/empty_resume.txt`

#### Execution Results

- Empty input detected.
- Gemini API call skipped.
- No unnecessary API request made.
- Clear failure object returned.
- Token usage: 0.

#### Failure Response

```json
{
    "status": "failed",
    "attempts": 0,
    "error": "Resume is empty. Extraction skipped."
}
```

### Actual Console Output

```text
============================================================
AI RESUME ANALYZER - VALIDATION AND RETRY
============================================================

Processing: messy_resume.txt
------------------------------------------------------------
Attempt 1: validation_error | Tokens: 399
  Reason: 1 validation error for ResumeData
years_of_experience
  Input should be less than or equal to 50
    [type=less_than_equal, input_value=55, input_type=int]

Attempt 2: api_error | Tokens: 0
  Reason: 503 UNAVAILABLE. Model temporarily experiencing high demand.

Attempt 3: success | Tokens: 783

Final Result:
{
    "status": "success",
    "attempts": 3,
    "data": {
        "candidate_name": "ARUN KUMAR",
        "skills": [
            "Python",
            "SQL",
            "FastAPI",
            "Machine Learning",
            "Git"
        ],
        "years_of_experience": null,
        "education": [
            "B.Tech Computer Science - ABC Engineering College"
        ],
        "strengths": [
            "Problem solving",
            "communication",
            "debugging"
        ],
        "gaps": []
    }
}

Processing: empty_resume.txt
------------------------------------------------------------
Attempt 0: skipped | Tokens: 0
  Reason: Resume is empty. Extraction skipped.

Final Result:
{
    "status": "failed",
    "attempts": 0,
    "error": "Resume is empty. Extraction skipped."
}
```

## 8. Token Usage Summary

Token usage is obtained from Gemini response metadata and recorded for each API response when available.

| Metric | Recorded Tokens |
|---|---:|
| Attempt 1 – Validation Error | 399 |
| Attempt 2 – API Error (usage unavailable) | 0 |
| Attempt 3 – Successful Response | 783 |
| **Total Recorded Tokens** | **1,182** |

The API returned no token usage metadata for the failed 503 request. Therefore, the recorded total does not include any unreported token consumption from that request.

The empty resume does not generate an API request, so its token usage is zero.

## 9. Logging

Every extraction attempt is recorded in:

```text
outputs/validation_logs.jsonl
```

Each log record contains:

- Timestamp
- Resume filename
- Attempt number
- Attempt status
- Input token count
- Output token count
- Total token count
- Validation or API error message

### Supported Log Statuses

| Status | Description |
|---|---|
| success | Pydantic validation succeeded |
| validation_error | LLM response failed Pydantic validation |
| api_error | Gemini API request failed |
| skipped | Resume was empty and extraction was skipped |

The logs help track validation failures, API errors, retry behaviour, and token consumption.

## 10. Installation and Execution

### Step 1: Clone the Repository

```powershell
git clone https://github.com/kalyanasundar66/Week4-Day4-SecondHalf-Task1-Validation-and-Retry.git

cd Week4-Day4-SecondHalf-Task1-Validation-and-Retry
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

```text
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your own Gemini API key.

**Security:** Never commit your actual API key or `.env` file to GitHub.

### Step 6: Run the Application

```powershell
python main.py
```

### Step 7: Inspect Execution Logs

```powershell
Get-Content outputs\validation_logs.jsonl
```

## 11. Key Learnings

1. Pydantic provides reliable validation for structured LLM outputs.
2. LLM responses may contain incorrect data types or values outside permitted constraints.
3. Sending validation errors back to an LLM can improve subsequent responses.
4. Retry limits prevent uncontrolled repeated extraction attempts.
5. API failures and validation failures should be handled separately.
6. Token usage logging helps monitor LLM usage and costs.
7. Empty input should be handled before making unnecessary API calls.
8. Structured JSON output improves the reliability of AI-powered applications.

## 12. Conclusion

The project successfully demonstrates structured LLM output validation, error feedback, automatic retry, API error handling, and token usage logging using Google Gemini and Pydantic.

The messy resume initially failed validation because its experience value exceeded the maximum permitted value of 50. The validation error was sent back to Gemini.

A temporary API 503 error occurred during the second attempt and was handled separately without being treated as a Pydantic validation error.

The third attempt successfully returned corrected JSON, and Pydantic validated the extracted information.

The empty resume was detected and handled without making an unnecessary API call.

The application completed the messy resume extraction in three attempts, with 1,182 recorded tokens. Token usage for the failed API request was unavailable.

The implementation demonstrates the practical application of:

- Pydantic validation
- Structured LLM output
- Retry with validation feedback
- API error handling
- Failure handling
- Token usage logging

## 13. GitHub Repository

**Project:** AI Resume Analyzer – Validation and Retry

**Repository:**

https://github.com/kalyanasundar66/Week4-Day4-SecondHalf-Task1-Validation-and-Retry