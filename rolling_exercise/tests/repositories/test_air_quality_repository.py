import pytest
from sqlalchemy.exc import IntegrityError

from src.models.city_average_aqi import CityAverageAqi
from src.repositories.air_quality_repository import AirQualityRepository
from tests.providers.aqi import Aqi, AqiResults
from tests.providers.city_days import City, Day
from tests.records import make_record


@pytest.fixture
def repository(session) -> AirQualityRepository:
    return AirQualityRepository(session)


def test_get_city_days_returns_only_those_dates(repository):
    repository.save_all(
        [
            make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD),
            make_record(Day.SECOND, City.AKKO, AqiResults.GOOD),
            make_record(Day.THIRD, City.EILAT, AqiResults.GOOD),
        ]
    )

    city_days = repository.get_city_days({Day.FIRST, Day.THIRD})

    assert city_days == {(Day.FIRST, City.HAIFA), (Day.THIRD, City.EILAT)}


def test_get_by_date_range_includes_both_ends(repository):
    repository.save_all(
        [
            make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD),
            make_record(Day.SECOND, City.HAIFA, AqiResults.GOOD),
            make_record(Day.THIRD, City.HAIFA, AqiResults.GOOD),
            make_record(Day.FOURTH, City.HAIFA, AqiResults.GOOD),
        ]
    )

    records = repository.get_by_date_range(Day.SECOND, Day.THIRD)

    assert [record.date for record in records] == [Day.SECOND, Day.THIRD]


def test_get_by_date_range_is_ordered_by_date_then_city(repository):
    repository.save_all(
        [
            make_record(Day.SECOND, City.HAIFA, AqiResults.GOOD),
            make_record(Day.SECOND, City.AKKO, AqiResults.GOOD),
            make_record(Day.FIRST, City.EILAT, AqiResults.GOOD),
        ]
    )

    records = repository.get_by_date_range(Day.FIRST, Day.SECOND)

    assert [record.city for record in records] == [City.EILAT, City.AKKO, City.HAIFA]


def test_get_by_city_returns_only_that_city(repository):
    repository.save_all(
        [
            make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD),
            make_record(Day.FIRST, City.AKKO, AqiResults.GOOD),
        ]
    )

    records = repository.get_by_city(City.HAIFA)

    assert [record.city for record in records] == [City.HAIFA]


def test_get_city_aqi_average_counts_only_that_city(repository):
    repository.save_all(
        [
            make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD),
            make_record(Day.SECOND, City.HAIFA, AqiResults.UNHEALTHY),
            make_record(Day.FIRST, City.AKKO, AqiResults.HAZARDOUS),
        ]
    )

    average = repository.get_city_aqi_average(City.HAIFA)

    assert average == (Aqi.GOOD + Aqi.UNHEALTHY) / 2


def test_get_city_aqi_average_of_city_without_records_is_none(repository):
    average = repository.get_city_aqi_average(City.HAIFA)

    assert average is None


def test_get_best_cities_returns_lowest_averages_first(repository):
    repository.save_all(
        [
            make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD),
            make_record(Day.SECOND, City.HAIFA, AqiResults.UNHEALTHY),
            make_record(Day.FIRST, City.NETANYA, AqiResults.HAZARDOUS),
            make_record(Day.FIRST, City.AKKO, AqiResults.MODERATE),
            make_record(Day.FIRST, City.EILAT, AqiResults.GOOD),
        ]
    )

    best_cities = repository.get_best_cities(count=3)

    assert best_cities == [
        CityAverageAqi(city=City.EILAT, average_aqi=Aqi.GOOD),
        CityAverageAqi(city=City.AKKO, average_aqi=Aqi.MODERATE),
        CityAverageAqi(city=City.HAIFA, average_aqi=(Aqi.GOOD + Aqi.UNHEALTHY) / 2),
    ]


def test_same_city_and_date_twice_is_refused(repository):
    repository.save_all([make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD)])

    with pytest.raises(IntegrityError):
        repository.save_all([make_record(Day.FIRST, City.HAIFA, AqiResults.GOOD)])
