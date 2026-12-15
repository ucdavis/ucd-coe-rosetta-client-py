from pydantic import BaseModel


class RosettaJobTypeID(BaseModel):
    job_type_id: str = ""
    job_type_description: str = ""

    def __str__(self):
        lines = [f"{k}: {v}" for k, v in self.model_dump().items()]
        return "\n".join(lines)
