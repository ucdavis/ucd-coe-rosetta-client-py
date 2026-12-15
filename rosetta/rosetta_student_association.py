from pydantic import BaseModel, model_validator


# Class for Rosetta Student Association
class RosettaStudentAssociation(BaseModel):
    iam_id: str = ""
    student_id: str = ""
    pidm: str = ""
    college_code: str = ""
    college_title: str = ""
    major_code: str = ""
    major_title: str = ""
    academic_level: str = ""
    class_level: str = ""

    @model_validator(mode="before")  # run before any validation
    @classmethod
    def apply_affiliation_overrides(cls, data: dict) -> dict:
        if data.get("lvl_affiliation_code"):
            data["academic_level"] = data["lvl_affiliation_code"]
        return data

    def __str__(self):
        lines = [f"{k}: {v}" for k, v in self.model_dump().items()]
        return "\n".join(lines)
