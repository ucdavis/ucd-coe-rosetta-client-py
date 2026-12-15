from rosetta import (
    RosettaDepartment,
    RosettaEmployeeAssociation,
    RosettaIdentity,
    RosettaJobTypeID,
    RosettaPerson,
    RosettaStudentAssociation,
)


def test_job_type_id():
    jti = RosettaJobTypeID()
    assert jti.job_type_id == ""
    assert jti.job_type_description == ""


def test_rosetta_person_defaults():
    p = RosettaPerson()
    assert p.iam_id == ""
    assert p.login_id == ""
    assert p.mothra_id == ""
    assert p.employee_id == ""
    assert p.student_id == ""
    assert p.pidm == ""
    assert p.display_name == ""
    assert p.email_address_campus == ""
    assert p.lived_first_name == ""
    assert p.lived_last_name == ""
    assert p.lived_pronouns == ""
    assert p.affiliation_employee is False
    assert p.affiliation_faculty is False
    assert p.affiliation_student is False
    assert p.affiliation_student_applicant is False
    assert p.affiliation_health_affiliate is False
    assert p.affiliation_temporary_affiliate is False
    assert p.employment_is_academic is False
    assert p.employment_is_faculty is False
    assert p.employment_is_campus_employee is False
    assert p.employment_is_health_employee is False
    assert p.student_associations == []
    assert p.employee_associations == []


def test_rosetta_identity_defaults():
    i = RosettaIdentity()
    assert i.iam_id == ""
    assert i.display_name == ""
    assert i.campus_email == ""
    assert i.login_id == ""
    assert i.employee_id == ""
    assert i.student_id == ""
    assert i.mothra_id == ""
    assert i.department_id == ""


def test_rosetta_employee_association_defaults():
    ea = RosettaEmployeeAssociation()
    assert ea.iam_id == ""
    assert ea.employee_id == ""
    assert ea.position_number == ""
    assert ea.position_title == ""
    assert ea.department_id == ""
    assert ea.department_title == ""
    assert ea.division_id == ""
    assert ea.organization_id == ""
    assert ea.status == ""
    assert ea.fte_percentage == ""
    assert ea.job_type_id == ""
    assert ea.is_health_position == ""
    assert ea.is_campus_position == ""


def test_rosetta_student_association_defaults():
    sa = RosettaStudentAssociation()
    assert sa.iam_id == ""
    assert sa.student_id == ""
    assert sa.pidm == ""
    assert sa.college_code == ""
    assert sa.college_title == ""
    assert sa.major_code == ""
    assert sa.major_title == ""
    assert sa.academic_level == ""
    assert sa.class_level == ""


def test_rosetta_department_defaults():
    d = RosettaDepartment()
    assert d.department_id == ""
    assert d.department_title == ""
    assert d.department_short_title == ""
    assert d.subdivision_id == ""
    assert d.subdivision_title == ""
    assert d.division_id == ""
    assert d.division_title == ""
    assert d.organization_id == ""
    assert d.organization_title == ""
