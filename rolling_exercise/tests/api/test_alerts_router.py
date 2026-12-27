import pytest
from fastapi import status

from tests.api.uploads import upload_rows
from tests.providers.aqi import Aqi
from tests.providers.city_days import City, Day
from tests.providers.csv_content import CsvRow


def test_only_rows_over_the_threshold_become_alerts(client):
    upload_rows(client, CsvRow.VALID, CsvRow.OVER_THRESHOLD_IN_AKKO)

    response = client.get("/alerts")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"date": Day.FIRST.isoformat(), "city": City.AKKO, "aqi": Aqi.MAX}]


def test_alerts_by_date_returns_only_that_date(client):
    upload_rows(client, CsvRow.OVER_THRESHOLD, CsvRow.OVER_THRESHOLD_ON_NEXT_DAY)

    response = client.get("/alerts/by-date", params={"date": Day.SECOND})

    assert response.status_code == status.HTTP_200_OK
    assert [alert["date"] for alert in response.json()] == [Day.SECOND.isoformat()]


def test_alerts_by_city_returns_only_that_city(client):
    upload_rows(client, CsvRow.OVER_THRESHOLD, CsvRow.OVER_THRESHOLD_IN_AKKO)

    response = client.get("/alerts/by-city", params={"city": City.HAIFA})

    assert response.status_code == status.HTTP_200_OK
    assert [alert["city"] for alert in response.json()] == [City.HAIFA]


@pytest.mark.parametrize("city", [City.HAIFA, City.EILAT], ids=["city with clean air", "city without records"])
def test_city_without_alerts_gets_empty_list(client, city):
    upload_rows(client, CsvRow.VALID)

    response = client.get("/alerts/by-city", params={"city": city})

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_invalid_date_is_unprocessable(client):
    response = client.get("/alerts/by-date", params={"date": Day.INVALID})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
