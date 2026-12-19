import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ml.src.aqi import indian_aqi, sub_index, PM25_BREAKPOINTS


def test_pm25_breakpoints():
    assert sub_index(0, PM25_BREAKPOINTS) == 0
    assert sub_index(30, PM25_BREAKPOINTS) == 50
    assert sub_index(60, PM25_BREAKPOINTS) == 100
    assert sub_index(90, PM25_BREAKPOINTS) == 200
    assert sub_index(500, PM25_BREAKPOINTS) == 500
    assert sub_index(9999, PM25_BREAKPOINTS) == 500  # capped


def test_categories():
    assert indian_aqi(20, 40)["category"] == "Good"
    assert indian_aqi(45, 80)["category"] == "Satisfactory"
    assert indian_aqi(75, 150)["category"] == "Moderate"
    assert indian_aqi(110, 300)["category"] == "Poor"
    assert indian_aqi(200, 400)["category"] == "Very Poor"
    assert indian_aqi(400, 550)["category"] == "Severe"


def test_dominant_pollutant_and_missing():
    assert indian_aqi(20, 300)["dominant_pollutant"] == "PM10"
    assert indian_aqi(None, None)["aqi"] is None
