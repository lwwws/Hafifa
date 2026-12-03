from src.models.aqi_result import AqiResult


class AqiLevel:
    GOOD = "Good"
    MODERATE = "Moderate"
    UNHEALTHY_FOR_SENSITIVE_GROUPS = "Unhealthy for Sensitive Groups"
    UNHEALTHY = "Unhealthy"
    VERY_UNHEALTHY = "Very Unhealthy"
    HAZARDOUS = "Hazardous"


class Pm25:
    GOOD = 5
    TOP_OF_GOOD = 12
    MODERATE = 20
    UNHEALTHY_FOR_SENSITIVE_GROUPS = 40
    UNHEALTHY = 100
    VERY_UNHEALTHY = 200
    HAZARDOUS = 300


class No2:
    GOOD = 10
    VERY_UNHEALTHY = 700


class Co2:
    GOOD = 1
    # Above the highest CO2 breakpoint of the given AQI function
    ABOVE_HIGHEST_BREAKPOINT = 450


class Aqi:
    GOOD = 30
    TOP_OF_GOOD = 50
    MODERATE = 70
    UNHEALTHY = 160
    HAZARDOUS = 400
    MAX = 500


class AqiResults:
    GOOD = AqiResult(aqi=Aqi.GOOD, aqi_level=AqiLevel.GOOD)
    MODERATE = AqiResult(aqi=Aqi.MODERATE, aqi_level=AqiLevel.MODERATE)
    UNHEALTHY = AqiResult(aqi=Aqi.UNHEALTHY, aqi_level=AqiLevel.UNHEALTHY)
    HAZARDOUS = AqiResult(aqi=Aqi.HAZARDOUS, aqi_level=AqiLevel.HAZARDOUS)
