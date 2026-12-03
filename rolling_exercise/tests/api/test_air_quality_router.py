import pytest
from fastapi import status

from tests.api.uploads import upload_rows
from tests.providers.city_days import City, Day
from tests.providers.csv_content import CsvRow


def test_date_range_returns_records_from_start_to_end(client):
    upload_rows(client, CsvRow.VALID, CsvRow.VALID_ON_NEXT_DAY)

    response = client.get("/air-quality", params={"start_date": Day.FIRST, "end_date": Day.SECOND})

    assert response.status_code == status.HTTP_200_OK
    assert [record["date"] for record in response.json()] == [Day.FIRST.isoformat(), Day.SECOND.isoformat()]


def test_record_has_pollutants_and_aqi(client):
    upload_rows(client, CsvRow.VALID)

    response = client.get("/air-quality", params={"start_date": Day.FIRST, "end_date": Day.FIRST})

    assert response.status_code == status.HTTP_200_OK
    assert [set(record) for record in response.json()] == [{"date", "city", "pm25", "no2", "co2", "aqi", "aqi_level"}]


def test_date_range_with_start_after_end_is_unprocessable(client):
    response = client.get("/air-quality", params={"start_date": Day.SECOND, "end_date": Day.FIRST})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_by_city_returns_city_records_ordered_by_date(client):
    upload_rows(client, CsvRow.VALID_ON_NEXT_DAY, CsvRow.VALID, CsvRow.VALID_IN_AKKO)

    response = client.get("/air-quality/by-city", params={"city": City.HAIFA})

    assert response.status_code == status.HTTP_200_OK
    assert [(record["date"], record["city"]) for record in response.json()] == [
        (Day.FIRST.isoformat(), City.HAIFA),
        (Day.SECOND.isoformat(), City.HAIFA),
    ]


def test_city_query_matches_whatever_its_case(client):
    upload_rows(client, CsvRow.VALID)

    response = client.get("/air-quality/by-city", params={"city": City.HAIFA.upper()})

    assert response.status_code == status.HTTP_200_OK
    assert [record["city"] for record in response.json()] == [City.HAIFA]


def test_aqi_history_returns_date_and_aqi_of_each_day(client):
    upload_rows(client, CsvRow.VALID, CsvRow.VALID_ON_NEXT_DAY)

    response = client.get("/air-quality/aqi-history", params={"city": City.HAIFA})

    assert response.status_code == status.HTTP_200_OK
    assert [entry["date"] for entry in response.json()] == [Day.FIRST.isoformat(), Day.SECOND.isoformat()]
    assert [set(entry) for entry in response.json()] == [{"date", "aqi", "aqi_level"}] * 2


def test_aqi_average_returns_the_city_and_its_average(client):
    upload_rows(client, CsvRow.VALID)
    (record,) = client.get("/air-quality/by-city", params={"city": City.HAIFA}).json()

    response = client.get("/air-quality/aqi-average", params={"city": City.HAIFA})

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"city": City.HAIFA, "average_aqi": record["aqi"]}


def test_best_cities_returns_three_by_default(client):
    upload_rows(client, CsvRow.VALID, CsvRow.VALID_IN_AKKO, CsvRow.VALID_IN_EILAT, CsvRow.VALID_IN_NETANYA)

    response = client.get("/air-quality/best-cities")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 3


def test_best_cities_count_can_be_chosen(client):
    upload_rows(client, CsvRow.VALID, CsvRow.VALID_IN_AKKO, CsvRow.VALID_IN_EILAT, CsvRow.VALID_IN_NETANYA)

    response = client.get("/air-quality/best-cities", params={"count": 4})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 4


def test_best_cities_count_below_one_is_unprocessable(client):
    response = client.get("/air-quality/best-cities", params={"count": 0})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.parametrize("url", ["/air-quality/by-city", "/air-quality/aqi-history", "/air-quality/aqi-average"])
def test_city_without_records_is_not_found(client, url):
    upload_rows(client, CsvRow.VALID)

    response = client.get(url, params={"city": City.EILAT})

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"No air quality data for {City.EILAT}"}
