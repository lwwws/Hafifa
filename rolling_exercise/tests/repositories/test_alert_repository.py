import pytest

from src.repositories.air_quality_repository import AirQualityRepository
from src.repositories.alert_repository import AlertRepository
from tests.providers.aqi import AqiResults
from tests.providers.city_days import City, Day
from tests.records import make_record


@pytest.fixture
def air_quality_repository(session) -> AirQualityRepository:
    return AirQualityRepository(session)


@pytest.fixture
def repository(session) -> AlertRepository:
    return AlertRepository(session)


def test_alert_is_saved_with_its_record(repository, air_quality_repository):
    record = make_record(Day.FIRST, City.HAIFA, AqiResults.HAZARDOUS, with_alert=True)
    air_quality_repository.save_all([record])

    (alert,) = repository.get_all()

    assert alert.air_quality_record_id == record.id


def test_get_all_is_ordered_by_date_then_city(repository, air_quality_repository):
    air_quality_repository.save_all(
        [
            make_record(Day.SECOND, City.HAIFA, AqiResults.HAZARDOUS, with_alert=True),
            make_record(Day.SECOND, City.AKKO, AqiResults.HAZARDOUS, with_alert=True),
            make_record(Day.FIRST, City.EILAT, AqiResults.HAZARDOUS, with_alert=True),
        ]
    )

    alerts = repository.get_all()

    assert [(alert.date, alert.city) for alert in alerts] == [
        (Day.FIRST, City.EILAT),
        (Day.SECOND, City.AKKO),
        (Day.SECOND, City.HAIFA),
    ]
