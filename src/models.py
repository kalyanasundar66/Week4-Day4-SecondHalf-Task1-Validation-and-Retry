
from pydantic import BaseModel, Field, ConfigDict


class ResumeData(BaseModel):
    """
    Pydantic model for validating extracted resume information.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    candidate_name: str = Field(
        min_length=2,
        description="Full name of the candidate"
    )

    skills: list[str] = Field(
        min_length=1,
        description="At least one technical or professional skill"
    )

    years_of_experience: float | None = Field(
    default=None,
    ge=0,
    le=50,
    description="Professional experience between 0 and 50 years; use null if the stated value is outside this range"
)

    education: list[str] = Field(
        description="Educational qualifications"
    )

    strengths: list[str] = Field(
        description="Candidate's professional strengths"
    )

    gaps: list[str] = Field(
        description="Missing or unclear resume information"
    )
