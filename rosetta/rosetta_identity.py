from pydantic import BaseModel


# Class for Rosetta User Identity
class RosettaIdentity(BaseModel):
    iam_id: str = ""
    display_name: str = ""
    campus_email: str = ""
    login_id: str = ""
    employee_id: str = ""
    student_id: str = ""
    mothra_id: str = ""
    ucnet_id: str = ""
    pidm: str = ""
    cosmos_id: str = ""
    cpe_id: str = ""
    health_affiliate_id: str = ""
    ucanr_id: str = ""
    usda_whnrc_id: str = ""
    affiliate_id: str = ""
    department_id: str = ""

    def __str__(self):
        lines = [f"{k}: {v}" for k, v in self.model_dump().items()]
        return "\n".join(lines)
