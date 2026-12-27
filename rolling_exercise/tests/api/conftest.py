import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.configs.settings import ApiSettings
from tests.providers.settings import TestSettings


@pytest.fixture
def settings(tmp_path) -> ApiSettings:
    return ApiSettings(
        log_file_path=tmp_path / "test.log",
        database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        alert_aqi_threshold=TestSettings.ALERT_AQI_THRESHOLD,
        api_host=TestSettings.API_HOST,
        api_port=TestSettings.API_PORT,
        max_request_body_size_bytes=TestSettings.MAX_REQUEST_BODY_SIZE_BYTES,
        default_best_cities_count=TestSettings.DEFAULT_BEST_CITIES_COUNT,
    )


@pytest.fixture
def client(settings) -> TestClient:
    return TestClient(create_app(settings))
