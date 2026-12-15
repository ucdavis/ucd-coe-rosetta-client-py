from pydantic import BaseModel


# Class for Rosetta Department
class RosettaDepartment(BaseModel):
    department_id: str = ""
    department_title: str = ""
    department_short_title: str = ""
    subdivision_id: str = ""
    subdivision_title: str = ""
    subdivision_l4_id: str = ""
    subdivision_l4_title: str = ""
    division_id: str = ""
    division_title: str = ""
    organization_id: str = ""
    organization_title: str = ""

    def __str__(self):
        lines = [f"{k}: {v}" for k, v in self.model_dump().items()]
        return "\n".join(lines)
