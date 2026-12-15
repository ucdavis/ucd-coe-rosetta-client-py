from datetime import datetime, timedelta
from enum import StrEnum

import requests

from .rosetta_department import RosettaDepartment
from .rosetta_employee_association import RosettaEmployeeAssociation
from .rosetta_identity import RosettaIdentity
from .rosetta_job_type_id import RosettaJobTypeID
from .rosetta_person import RosettaPerson
from .rosetta_student_association import RosettaStudentAssociation


class RosettaAPIWorker:
    def __init__(
        self, base_url: str, token_url: str, client_id: str, client_secret: str
    ):
        # Validate Parameters
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("Base URL is missing")

        if not isinstance(token_url, str) or not token_url.strip():
            raise ValueError("Token URL is missing")

        if not isinstance(client_id, str) or not client_id.strip():
            raise ValueError("Client ID is missing")

        if not isinstance(client_secret, str) or not client_secret.strip():
            raise ValueError("Client Secret is missing")

        self.base_url = (
            base_url.strip().rstrip("/") + "/"
        )  # Ensure Base URL Ends with a Forward Slash
        self.token_url = token_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.oath_token = ""
        self.expires_in = datetime.now() + timedelta(hours=-1)
        self.error_count = 0

    class PeopleSearchBy(StrEnum):
        IAMID = "iamid"
        IAMIDS = "iamids"
        IAMIDSALLSTATE = "affiliationState=all&iamids"
        LOGINID = "loginid"
        LOGINIDALLSTATE = "affiliationState=all&loginid"
        EMAIL = "email"
        EMPLOYEEID = "employeeid"
        STUDENTID = "studentid"
        PIDM = "pidm"
        MAILID = "mailid"
        MAILIDALLSTATE = "affiliationState=all&mailid"
        DEPARTMENT = "department"

    class EmployeeSearchBy(StrEnum):
        IAMID = "iamid"
        DEPARTMENTID = "departmentid"
        DIVISIONID = "divisionid"
        SUBDIVISIONID = "subdivisionid"
        SUBDIVISIONL4ID = "subdivisionl4id"
        ORGANIZATIONID = "organizationid"

    class StudentSearchBy(StrEnum):
        IAMID = "iamid"
        PIDM = "pidm"
        STUDENTID = "studentid"
        MAJORCODE = "majorcode"
        COLLEGECODE = "collegecode"

    class PeoplePostLookupBy(StrEnum):
        IAMIDS = "iamids"
        EMAILS = "emails"
        LOGINIDS = "loginids"
        EMPLOYEEIDS = "employeeids"
        STUDENTIDS = "studentids"
        PIDMS = "pidms"
        MOTHRAIDS = "mothraids"

    class IdentitySearchBy(StrEnum):
        IAMID = "iamid"
        LOGINID = "loginid"
        EMPLOYEEID = "employeeid"
        MOTHRAID = "mothraid"
        EMAIL = "email"
        DEPARTMENTID = "departmentid"

    class IdentityPostLookupBy(StrEnum):
        IAMIDS = "iamids"
        EMAILS = "emails"
        LOGINIDS = "loginids"
        EMPLOYEEIDS = "employeeids"
        MOTHRAIDS = "mothraids"

    ############################################
    # Rosetta API Call Functions
    ############################################

    def check_oauth_token(self) -> bool:
        # Var for Return Status
        b_token_status = True

        if self.expires_in < datetime.now() + timedelta(minutes=1):
            # Configure OAuth Header
            headersOAuthCall = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": "CLIENT_CREDENTIALS",
                "scope": "read:public",
            }

            # Make Rest Call to Token EndPoint to Get Access Token
            responseTokenInfo = requests.post(self.token_url, headers=headersOAuthCall)

            if responseTokenInfo.status_code == 200:
                # Var for Response Headers
                # unused
                # responseHeaders = responseTokenInfo.headers

                # Var for Response Json Data
                responseData = responseTokenInfo.json()

                if len(responseData["access_token"]) > 0:
                    self.oath_token = responseData["access_token"]
                    self.expires_in = datetime.now() + timedelta(
                        seconds=responseData["expires_in"]
                    )
                else:
                    b_token_status = False
                    self.error_count += 1

            else:
                b_token_status = False
                self.error_count += 1

        return b_token_status

    def get_departments(self) -> list[RosettaDepartment]:

        # Var for Returned Department List
        departments: list[RosettaDepartment] = []

        if self.check_oauth_token():
            # Var for Header for EndPoint Call
            headerEPCall = {"Authorization": "Bearer " + self.oath_token}

            # Var for URI
            departmentsUri = self.base_url + "employee-association/departments"

            # Make Get API Call
            responseDepartments = requests.get(departmentsUri, headers=headerEPCall)

            # Check Returned Status Code
            if responseDepartments.status_code == 200:
                # Var for Response Data
                responseData = responseDepartments.json()

                for ucd_dept in responseData:
                    parsed_dept = self.parse_rosetta_department_json(ucd_dept)
                    departments.append(parsed_dept)

            else:
                self.error_count += 1

        return departments

    def get_job_type_ids(self) -> list[RosettaJobTypeID]:

        # Var for Returned Job Type ID List
        ucd_jtids: list[RosettaJobTypeID] = []

        if self.check_oauth_token():
            # Var for Header for EndPoint Call
            headerEPCall = {"Authorization": "Bearer " + self.oath_token}

            # Var for URI
            jtidsUri = self.base_url + "employee-association/jobtypeids"

            # Make Get API Call
            responseJTIDs = requests.get(jtidsUri, headers=headerEPCall)

            # Check Returned Status Code
            if responseJTIDs.status_code == 200:
                # Var for Response Data
                responseData = responseJTIDs.json()

                for ucd_jtid in responseData:
                    parsed_jtid = self.parse_rosetta_job_type_id_json(ucd_jtid)
                    ucd_jtids.append(parsed_jtid)

            else:
                self.error_count += 1

        return ucd_jtids

    def get_student_associations_by_search_term(
        self, search_by: StudentSearchBy, search_term: str
    ) -> list[RosettaStudentAssociation]:

        # Var for Returned Student Association List
        student_assocs: list[RosettaStudentAssociation] = []

        # Var for Search Result Limit
        n_srch_rslt_limit = 400

        # Var for Search Result Offset
        n_srch_rslt_offset = 0

        # Var for Retrieve More Search Results
        b_retr_more_srch_rslts = True

        while b_retr_more_srch_rslts == True:
            if self.check_oauth_token():
                # Var for Header of Student Association EndPoint Call
                headerEPCall = {"Authorization": "Bearer " + self.oath_token}

                # Var for URI
                studentUri = (
                    self.base_url
                    + "student-association?"
                    + search_by
                    + "="
                    + search_term
                    + "&offset="
                    + str(n_srch_rslt_offset)
                    + "&limit="
                    + str(n_srch_rslt_limit)
                    + "&count=true"
                )

                # Call to Student Association Endpoint
                responseStdntAssoc = requests.get(studentUri, headers=headerEPCall)

                # Check Returned Status Code
                if responseStdntAssoc.status_code == 200:
                    # Pull X-Total-Count and X-Response-Count Values
                    nTotalCnt: int | None = int(
                        responseStdntAssoc.headers.get("x-total-count")
                    )
                    nRspnCnt: int | None = int(
                        responseStdntAssoc.headers.get("x-response-count")
                    )

                    # Check Total and Reponse Counts are Not Empty
                    if (
                        nTotalCnt is not None
                        and nTotalCnt > 0
                        and nRspnCnt is not None
                        and nRspnCnt > 0
                    ):
                        # Var for Response Data
                        responseData = responseStdntAssoc.json()

                        # Go Through Response Data and Parse It Out
                        for stdnt_assc in responseData:
                            parsed_stdnt_assc = self.parse_rosetta_student_assoc_json(
                                stdnt_assc
                            )
                            student_assocs.append(parsed_stdnt_assc)

                        # Increment Offset
                        n_srch_rslt_offset += n_srch_rslt_limit

                        # Check Offset to Total Count
                        if n_srch_rslt_offset >= nTotalCnt:
                            b_retr_more_srch_rslts = False

                    else:
                        b_retr_more_srch_rslts = False

                else:
                    b_retr_more_srch_rslts = False
                    self.error_count += 1

            else:
                b_retr_more_srch_rslts = False
                self.error_count += 1

        return student_assocs

    def get_employee_associations_by_search_term(
        self, search_by: EmployeeSearchBy, search_term: str
    ) -> list[RosettaEmployeeAssociation]:

        # Var for Returned Employee Association List
        employee_assocs: list[RosettaEmployeeAssociation] = []

        # Var for Search Result Limit
        n_srch_rslt_limit = 400

        # Var for Search Result Offset
        n_srch_rslt_offset = 0

        # Var for Retrieve More Search Results
        b_retr_more_srch_rslts = True

        while b_retr_more_srch_rslts == True:
            if self.check_oauth_token():
                # Var for Header of Employee Association EndPoint Call
                headerEPCall = {"Authorization": "Bearer " + self.oath_token}

                # Var for URI
                employeeUri = (
                    self.base_url
                    + "employee-association?"
                    + search_by
                    + "="
                    + search_term
                    + "&offset="
                    + str(n_srch_rslt_offset)
                    + "&limit="
                    + str(n_srch_rslt_limit)
                    + "&count=true"
                )

                # Call to Employee Association Endpoint
                responseEmpAssoc = requests.get(employeeUri, headers=headerEPCall)

                # Check Returned Status Code
                if responseEmpAssoc.status_code == 200:
                    # Pull X-Total-Count and X-Response-Count Values
                    nTotalCnt: int | None = int(
                        responseEmpAssoc.headers.get("x-total-count")
                    )
                    nRspnCnt: int | None = int(
                        responseEmpAssoc.headers.get("x-response-count")
                    )

                    # Check Total and Reponse Counts are Not Empty
                    if (
                        nTotalCnt is not None
                        and nTotalCnt > 0
                        and nRspnCnt is not None
                        and nRspnCnt > 0
                    ):
                        # Var for Response Data
                        responseData = responseEmpAssoc.json()

                        for emp_assc in responseData:
                            parsed_emp_assc = self.parse_rosetta_employee_assoc_json(
                                emp_assc
                            )
                            employee_assocs.append(parsed_emp_assc)

                        # Increment Offset
                        n_srch_rslt_offset += n_srch_rslt_limit

                        # Check Offset to Total Count
                        if n_srch_rslt_offset >= nTotalCnt:
                            b_retr_more_srch_rslts = False

                    else:
                        b_retr_more_srch_rslts = False

                else:
                    b_retr_more_srch_rslts = False
                    self.error_count += 1

            else:
                b_retr_more_srch_rslts = False
                self.error_count += 1

        return employee_assocs

    def get_people_by_search_term(
        self, search_by: PeopleSearchBy, search_term: str
    ) -> list[RosettaPerson]:
        # Var for Returned People List
        people: list[RosettaPerson] = []

        # Var for Search Result Limit
        n_srch_rslt_limit = 400

        # Var for Search Result Offset
        n_srch_rslt_offset = 0

        # Var for Retrieve More Search Results
        b_retr_more_srch_rslts = True

        while b_retr_more_srch_rslts == True:
            if self.check_oauth_token():
                # Var for Header of People EndPoint Call
                headerEPCall = {"Authorization": "Bearer " + self.oath_token}

                # Var for URI
                peopleUri = (
                    self.base_url
                    + "people?"
                    + search_by
                    + "="
                    + search_term
                    + "&offset="
                    + str(n_srch_rslt_offset)
                    + "&limit="
                    + str(n_srch_rslt_limit)
                    + "&count=true"
                )

                # Call to People Endpoint
                responsePeople = requests.get(peopleUri, headers=headerEPCall)

                # Check Returned Status Code
                if responsePeople.status_code == 200:
                    # Pull X-Total-Count and X-Response-Count Values
                    nTotalCnt: int | None = int(
                        responsePeople.headers.get("x-total-count")
                    )
                    nRspnCnt: int | None = int(
                        responsePeople.headers.get("x-response-count")
                    )

                    # Check Total and Reponse Counts are Not Empty
                    if (
                        nTotalCnt is not None
                        and nTotalCnt > 0
                        and nRspnCnt is not None
                        and nRspnCnt > 0
                    ):
                        # Var for Response Data
                        responseData = responsePeople.json()

                        for person in responseData:
                            parsed_person = self.parse_rosetta_person_json(person)
                            people.append(parsed_person)

                        # Increment Offset
                        n_srch_rslt_offset += n_srch_rslt_limit

                        # Check Offset to Total Count
                        if n_srch_rslt_offset >= nTotalCnt:
                            b_retr_more_srch_rslts = False

                    else:
                        b_retr_more_srch_rslts = False

                else:
                    b_retr_more_srch_rslts = False
                    self.error_count += 1

            else:
                b_retr_more_srch_rslts = False
                self.error_count += 1

        return people

    def post_mass_people_lookup(
        self, lookup_by: PeoplePostLookupBy, setMPL: set
    ) -> list[RosettaPerson]:

        # Var for Returned People List
        people: list[RosettaPerson] = []

        # Var for Mass People Lookup Data
        mpl_data = {}

        # Dynamically Add Properties
        mpl_data["limit"] = 0
        mpl_data[lookup_by] = []

        # Load MPL Lookup ID Array
        for mpl_id in setMPL:
            mpl_data[lookup_by].append(mpl_id)

        # Set Limit (Adding Extra Just in Case)
        mpl_data["limit"] = len(mpl_data[lookup_by]) + 10

        if self.check_oauth_token():
            # Var for Header of People EndPoint Call
            headerEPCall = {"Authorization": "Bearer " + self.oath_token}

            # Var for URI
            peopleUri = self.base_url + "people"

            # Make Post API Call
            responsePeople = requests.post(
                peopleUri, json=mpl_data, headers=headerEPCall
            )

            # Check Returned Status Code
            if responsePeople.status_code == 200:
                # Var for Response Data
                responseData = responsePeople.json()

                for person in responseData:
                    parsed_person = self.parse_rosetta_person_json(person)
                    people.append(parsed_person)

            else:
                self.error_count += 1

        else:
            self.error_count += 1

        return people

    def get_identities_by_search_term(
        self, search_by: IdentitySearchBy, search_term: str
    ) -> list[RosettaIdentity]:
        # Var for Returned Identities List
        identities: list[RosettaIdentity] = []

        if self.check_oauth_token():
            # Var for Header of Identities EndPoint Call
            headerEPCall = {"Authorization": "Bearer " + self.oath_token}

            # Var for URI
            identityUri = self.base_url + "identity?" + search_by + "=" + search_term

            # Call to Identity Endpoint
            responseIdentity = requests.get(identityUri, headers=headerEPCall)

            # Check Returned Status Code
            if responseIdentity.status_code == 200:
                # Var for Response Data
                responseData = responseIdentity.json()

                for identity in responseData:
                    parsed_identity = self.parse_rosetta_identity_json(identity)
                    identities.append(parsed_identity)

            else:
                self.error_count += 1

        else:
            self.error_count += 1

        return identities

    def post_mass_identities_lookup(
        self, lookup_by: IdentityPostLookupBy, setMIL: set
    ) -> list[RosettaIdentity]:

        # Var for Returned Identities List
        identities: list[RosettaIdentity] = []

        # Var for Mass Identities Lookup Data
        mil_data = {}
        mil_data[lookup_by] = []

        # Load MIL Lookup ID Array
        for mil_id in setMIL:
            mil_data[lookup_by].append(mil_id)

        if self.check_oauth_token():
            # Var for Header of People EndPoint Call
            headerEPCall = {"Authorization": "Bearer " + self.oath_token}

            # Var for URI
            identityUri = self.base_url + "identity"

            # Make Post API Call
            responseIdentity = requests.post(
                identityUri, json=mil_data, headers=headerEPCall
            )

            # Check Returned Status Code
            if responseIdentity.status_code == 200:
                # Var for Response Data
                responseData = responseIdentity.json()

                for uidentity in responseData:
                    parsed_identity = self.parse_rosetta_identity_json(uidentity)
                    identities.append(parsed_identity)

            else:
                self.error_count += 1

        else:
            self.error_count += 1

        return identities

    #################################
    # Parsing Rosetta Json Functions
    #################################

    def parse_rosetta_identity_json(self, ucdidentity) -> RosettaIdentity:
        return RosettaIdentity.model_validate(ucdidentity)

    def parse_rosetta_job_type_id_json(self, ucdjtid) -> RosettaJobTypeID:
        return RosettaJobTypeID.model_validate(ucdjtid)

    def parse_rosetta_department_json(self, ucddept) -> RosettaDepartment:
        return RosettaDepartment.model_validate(ucddept)

    def parse_rosetta_student_assoc_json(self, stdntassoc) -> RosettaStudentAssociation:
        return RosettaStudentAssociation.model_validate(stdntassoc)

    def parse_rosetta_employee_assoc_json(self, empassoc) -> RosettaEmployeeAssociation:
        return RosettaEmployeeAssociation.model_validate(empassoc)

    def parse_rosetta_person_json(self, person) -> RosettaPerson:
        rosetta_person = RosettaPerson()

        rosetta_person.display_name = person.get("displayname", "")
        rosetta_person.iam_id = person.get("iam_id", "")
        rosetta_person.create_date = person.get("create_date", "")
        rosetta_person.modified_date = person.get("modified_date", "")

        if jn_ids := person.get("id"):
            rosetta_person.iam_id = jn_ids.get("iam_id", rosetta_person.iam_id)
            rosetta_person.login_id = jn_ids.get("login_id", "")
            rosetta_person.mothra_id = jn_ids.get("mothra_id", "")
            rosetta_person.employee_id = jn_ids.get("employee_id", "")
            rosetta_person.student_id = jn_ids.get("student_id", "")
            rosetta_person.pidm = jn_ids.get("pidm", "")
            rosetta_person.ucnet_id = jn_ids.get("ucnet_id", "")
            rosetta_person.cpe_id = jn_ids.get("cpe_id", "")
            rosetta_person.affiliate_id = jn_ids.get("affiliate_id", "")

            if jn_mail := jn_ids.get("mail_id"):
                rosetta_person.mail_id_campus = jn_mail.get("campus", "")
                rosetta_person.mail_id_health = jn_mail.get("health", "")

        if jn_names := person.get("name"):
            rosetta_person.lived_first_name = jn_names.get("lived_first_name", "")
            rosetta_person.lived_last_name = jn_names.get("lived_last_name", "")
            rosetta_person.lived_pronouns = jn_names.get("lived_pronouns", "")

        if jn_email := person.get("email"):
            rosetta_person.email_address_campus = jn_email.get("campus", "")
            rosetta_person.email_address_health = jn_email.get("health", "")

        if jn_ps := person.get("provisioning_status"):
            rosetta_person.provisioning_status_primary = jn_ps.get("primary", "")
            rosetta_person.provisioning_status_employee = jn_ps.get("employee", "")
            rosetta_person.provisioning_status_faculty = jn_ps.get("faculty", "")
            rosetta_person.provisioning_status_student = jn_ps.get("student", "")
            rosetta_person.provisioning_status_student_applicant = jn_ps.get(
                "student_applicant", ""
            )
            rosetta_person.provisioning_status_cpe_affiliate = jn_ps.get(
                "cpe_affiliate", ""
            )
            rosetta_person.provisioning_status_temporary_affiliate = jn_ps.get(
                "temporary_affiliate", ""
            )

        if jn_aff := person.get("affiliation"):
            rosetta_person.affiliation_employee = (
                jn_aff.get("employee", "N").upper() == "Y"
            )
            rosetta_person.affiliation_faculty = (
                jn_aff.get("faculty", "N").upper() == "Y"
            )
            rosetta_person.affiliation_student = (
                jn_aff.get("student", "N").upper() == "Y"
            )
            rosetta_person.affiliation_student_applicant = (
                jn_aff.get("student_applicant", "N").upper() == "Y"
            )
            rosetta_person.affiliation_health_affiliate = (
                jn_aff.get("health_affiliate", "N").upper() == "Y"
            )
            rosetta_person.affiliation_temporary_affiliate = (
                jn_aff.get("temporary_affiliate", "N").upper() == "Y"
            )

        if jn_emp := person.get("employment_status"):
            rosetta_person.employment_is_academic = (
                jn_emp.get("is_academic", "N").upper() == "Y"
            )
            rosetta_person.employment_is_academic_senate = (
                jn_emp.get("is_academic_senate", "N").upper() == "Y"
            )
            rosetta_person.employment_is_academic_federation = (
                jn_emp.get("is_academic_federation", "N").upper() == "Y"
            )
            rosetta_person.employment_is_faculty = (
                jn_emp.get("is_faculty", "N").upper() == "Y"
            )
            rosetta_person.employment_is_teaching_faculty = (
                jn_emp.get("is_teaching_faculty", "N").upper() == "Y"
            )
            rosetta_person.employment_is_ladder_rank = (
                jn_emp.get("is_ladder_rank", "N").upper() == "Y"
            )
            rosetta_person.employment_is_without_salary = (
                jn_emp.get("is_without_salary", "N").upper() == "Y"
            )
            rosetta_person.employment_is_msp = jn_emp.get("is_msp", "N").upper() == "Y"
            rosetta_person.employment_is_ssp = jn_emp.get("is_ssp", "N").upper() == "Y"
            rosetta_person.employment_is_manager = (
                jn_emp.get("is_manager", "N").upper() == "Y"
            )
            rosetta_person.employment_is_campus_employee = (
                jn_emp.get("is_campus_employee", "N").upper() == "Y"
            )
            rosetta_person.employment_is_health_employee = (
                jn_emp.get("is_health_employee", "N").upper() == "Y"
            )

        for employee_assoc in person.get("employee_association", []):
            parsed_emp_assoc = self.parse_rosetta_employee_assoc_json(employee_assoc)
            parsed_emp_assoc.iam_id = rosetta_person.iam_id
            rosetta_person.employee_associations.append(parsed_emp_assoc)

        for student_assoc in person.get("student_association", []):
            parsed_stdnt_assoc = self.parse_rosetta_student_assoc_json(student_assoc)
            parsed_stdnt_assoc.iam_id = rosetta_person.iam_id
            parsed_stdnt_assoc.student_id = rosetta_person.student_id
            parsed_stdnt_assoc.pidm = rosetta_person.pidm
            rosetta_person.student_associations.append(parsed_stdnt_assoc)

        return rosetta_person

    ############################################
    # Display Functions
    ############################################

    def display_rosetta_person_info(self, rosetta_peep: RosettaPerson):

        # Print Display Name Banner
        print("\n=============== " + rosetta_peep.display_name + " ===============\n")

        # Print Rosetta Person Basic Properties
        for property_name, value in rosetta_peep.model_dump().items():
            if (
                property_name != "employee_associations"
                and property_name != "student_associations"
            ):
                print(f"{property_name}: {value}")

        print(" ")

        # Print Employee Associations If Any
        if rosetta_peep.employee_associations is not None:
            for emp_ssoc in rosetta_peep.employee_associations:
                print(emp_ssoc)

        # Print Student Associations If Any
        if rosetta_peep.student_associations is not None:
            for stdnt_assoc in rosetta_peep.student_associations:
                print(stdnt_assoc)
