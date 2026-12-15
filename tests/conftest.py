import pytest
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from rosetta import RosettaAPIWorker


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
    )

    rosetta_base_url: str
    rosetta_oauth_url: str
    rosetta_client_id: str
    rosetta_client_secret: SecretStr


@pytest.fixture
def worker():
    """Valid worker with valid creds"""

    settings = Settings()

    # Initialize Rosetta API Worker
    rosetta_api_wrkr = RosettaAPIWorker(
        settings.rosetta_base_url,
        settings.rosetta_oauth_url,
        settings.rosetta_client_id,
        settings.rosetta_client_secret.get_secret_value(),
    )
    return rosetta_api_wrkr


@pytest.fixture
def person_json(worker):
    return worker.get_people_by_search_term(worker.PeopleSearchBy.LOGINID, "rcasteli")
