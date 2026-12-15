from datetime import datetime

import pytest

from rosetta import RosettaAPIWorker

# ── constructor ───────────────────────────────────────────────────────────────


def test_missing_base_url():
    with pytest.raises(ValueError):
        RosettaAPIWorker("", "token_url", "client_id", "client_secret")


def test_missing_token_url():
    with pytest.raises(ValueError):
        RosettaAPIWorker("base_url", "", "client_id", "client_secret")


def test_missing_client_id():
    with pytest.raises(ValueError):
        RosettaAPIWorker("base_url", "token_url", "", "client_secret")


def test_missing_client_secret():
    with pytest.raises(ValueError):
        RosettaAPIWorker("base_url", "token_url", "client_id", "")


def test_base_url_slash_fix(worker):
    assert worker.base_url.endswith("/")


def test_error_count_starts_at_zero(worker):
    assert worker.error_count == 0


def test_token_initially_expired():
    w = RosettaAPIWorker("https://base/", "https://token/", "id", "secret")
    assert w.expires_in < datetime.now()


# ── parse methods (no HTTP) ───────────────────────────────────────────────────


@pytest.fixture
def w():
    return RosettaAPIWorker("https://base/", "https://token/", "id", "secret")


def test_parse_job_type_id(w):
    result = w.parse_rosetta_job_type_id_json(
        {"job_type_id": "PSS1", "job_type_description": "Professional Staff"}
    )
    assert result.job_type_id == "PSS1"
    assert result.job_type_description == "Professional Staff"


def test_parse_department(w):
    result = w.parse_rosetta_department_json(
        {
            "department_id": "060000",
            "department_title": "COE Dean's Office",
            "division_id": "DIV01",
            "organization_id": "ORG01",
        }
    )
    assert result.department_id == "060000"
    assert result.department_title == "COE Dean's Office"
    assert result.division_id == "DIV01"


def test_parse_identity(w):
    result = w.parse_rosetta_identity_json(
        {
            "iam_id": "1234",
            "login_id": "jsmith",
            "campus_email": "jsmith@ucdavis.edu",
            "department_id": "060000",
        }
    )
    assert result.iam_id == "1234"
    assert result.login_id == "jsmith"
    assert result.campus_email == "jsmith@ucdavis.edu"
    assert result.department_id == "060000"


def test_parse_student_assoc(w):
    result = w.parse_rosetta_student_assoc_json(
        {
            "iam_id": "1234",
            "student_id": "999",
            "college_code": "EN",
            "major_code": "ECS",
        }
    )
    assert result.iam_id == "1234"
    assert result.college_code == "EN"
    assert result.major_code == "ECS"


def test_parse_student_assoc_lvl_affiliation_overwrites_academic_level(w):
    result = w.parse_rosetta_student_assoc_json(
        {
            "academic_level": "Graduate",
            "lvl_affiliation_code": "GR",
        }
    )
    assert result.academic_level == "GR"


def test_parse_employee_assoc(w):
    result = w.parse_rosetta_employee_assoc_json(
        {
            "iam_id": "1234",
            "department_id": "060000",
            "status": "A",
            "fte_percentage": "100",
        }
    )
    assert result.iam_id == "1234"
    assert result.status == "A"
    assert result.fte_percentage == "100"


def test_parse_person_flat_fields(w):
    result = w.parse_rosetta_person_json(
        {
            "iam_id": "1234",
            "displayname": "Jane Smith",
            "id": {"iam_id": "1234", "login_id": "jsmith"},
            "name": {"lived_first_name": "Jane", "lived_last_name": "Smith"},
        }
    )
    assert result.iam_id == "1234"
    assert result.display_name == "Jane Smith"
    assert result.login_id == "jsmith"
    assert result.lived_first_name == "Jane"


def test_parse_person_affiliation_y_becomes_true(w):
    result = w.parse_rosetta_person_json(
        {"affiliation": {"employee": "Y", "student": "N"}}
    )
    assert result.affiliation_employee is True
    assert result.affiliation_student is False


def test_parse_person_missing_nodes_ok(w):
    result = w.parse_rosetta_person_json({"iam_id": "1234"})
    assert result.iam_id == "1234"
    assert result.affiliation_student is False
    assert result.student_associations == []


# ── live API ──────────────────────────────────────────────────────────────────


def test_check_oauth_token(worker):
    assert worker.check_oauth_token()


def test_get_departments(worker):
    depts = worker.get_departments()
    assert len(depts) > 0
    assert depts[0].department_id != ""


def test_get_job_type_ids(worker):
    jtids = worker.get_job_type_ids()
    assert len(jtids) > 0
    assert jtids[0].job_type_id != ""


def test_get_people_by_login(worker):
    people = worker.get_people_by_search_term(worker.PeopleSearchBy.LOGINID, "rcasteli")
    assert len(people) > 0
    assert people[0].login_id == "rcasteli"


def test_post_mass_people_lookup(worker):
    uemp_assocs = worker.get_employee_associations_by_search_term(
        worker.EmployeeSearchBy.DEPARTMENTID, "024000"
    )
    iam_ids = {uemp_assoc.iam_id for uemp_assoc in uemp_assocs}
    people = worker.post_mass_people_lookup(worker.PeoplePostLookupBy.IAMIDS, iam_ids)

    assert len(people) > 0


def test_get_identities_by_login(worker):
    identities = worker.get_identities_by_search_term(
        worker.IdentitySearchBy.LOGINID, "rcasteli"
    )
    assert len(identities) > 0
    assert identities[0].login_id == "rcasteli"


def test_get_employee_assocs_by_iamid(worker, person_json):
    iamid = person_json[0].iam_id
    assocs = worker.get_employee_associations_by_search_term(
        worker.EmployeeSearchBy.IAMID, iamid
    )
    assert isinstance(assocs, list)


def test_error_count_unchanged_on_success(worker):
    before = worker.error_count
    worker.get_departments()
    assert worker.error_count == before
