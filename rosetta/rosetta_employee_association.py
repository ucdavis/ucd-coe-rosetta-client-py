from pydantic import BaseModel


# Class for Rosetta Employee Association
class RosettaEmployeeAssociation(BaseModel):
    iam_id: str = ""
    employee_record: str = ""
    employee_id: str = ""
    position_number: str = ""
    position_title: str = ""
    job_indicator: str = ""
    relationship_to_organization: str = ""
    employee_classification: str = ""
    employee_classification_description: str = ""
    status: str = ""
    hire_date: str = ""
    position_entry_date: str = ""
    fte_percentage: str = ""
    job_type_id: str = ""
    job_type_description: str = ""
    organization_id: str = ""
    organization_title: str = ""
    division_id: str = ""
    division_title: str = ""
    subdivision_id: str = ""
    subdivision_title: str = ""
    subdivision_l4_id: str = ""
    subdivision_l4_title: str = ""
    business_unit_id: str = ""
    business_unit_title: str = ""
    department_id: str = ""
    department_title: str = ""
    department_short_title: str = ""
    reports_to_position: str = ""
    reports_to_iam_id: str = ""
    reports_to_employee_id: str = ""
    is_health_position: str = ""
    is_campus_position: str = ""

    def __str__(self):
        lines = [f"{k}: {v}" for k, v in self.model_dump().items()]
        return "\n".join(lines)
