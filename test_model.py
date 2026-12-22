
from src.models import ResumeData

valid_data = {
    "candidate_name": "Arun Kumar",
    "skills": ["Python", "SQL"],
    "years_of_experience": 5,
    "education": ["B.Tech Computer Science"],
    "strengths": ["Problem solving"],
    "gaps": []
}

try:
    resume = ResumeData.model_validate(valid_data)
    print("Validation successful!")
    print(resume.model_dump())

except Exception as error:
    print("Validation failed:", error)
