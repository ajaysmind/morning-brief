# tests from section 9 of my proposal
# run from the project folder with: python -m pytest

import weather
import mta
import app as morning_app


# --- weather rules ---

def test_rain_and_cold():
    assert weather.get_advice(46, 70) == "Bring an umbrella and wear a jacket"

def test_rain_only():
    assert weather.get_advice(70, 70) == "Bring an umbrella"

def test_cold_only():
    assert weather.get_advice(45, 10) == "Wear a jacket"

def test_nice_day():
    assert weather.get_advice(70, 10) == "No umbrella or jacket needed today"

def test_exactly_50_percent_rain():
    assert weather.get_advice(70, 50) == "Bring an umbrella"


# --- zip codes ---

def test_good_zip():
    assert weather.is_valid_zip("10065")

def test_bad_zips():
    assert not weather.is_valid_zip("1234")
    assert not weather.is_valid_zip("abcde")
    assert not weather.is_valid_zip("")


# --- trains ---

def test_no_alerts_is_good_service():
    assert mta.get_train_status([], "6")["status"] == "Good Service"

def test_delay():
    alerts = [{"type": "Delays", "trains": ["Q"], "text": "Q trains are delayed"}]
    assert mta.get_train_status(alerts, "Q")["status"] == "Delays"
    assert mta.get_train_status(alerts, "6")["status"] == "Good Service"

def test_planned_work():
    alerts = [{"type": "Planned - Stops Skipped", "trains": ["6"], "text": "..."}]
    assert mta.get_train_status(alerts, "6")["status"] == "Planned Work"

def test_delay_beats_planned_work():
    alerts = [
        {"type": "Planned - Reroute", "trains": ["Q"], "text": "..."},
        {"type": "Delays", "trains": ["Q"], "text": "..."},
    ]
    assert mta.get_train_status(alerts, "Q")["status"] == "Delays"

def test_old_alerts_are_skipped():
    data = {"entity": [
        {"alert": {
            "active_period": [{"start": 100, "end": 200}],
            "informed_entity": [{"route_id": "Q"}],
            "transit_realtime.mercury_alert": {"alert_type": "Delays"},
        }}
    ]}
    assert mta.clean_alerts(data, 150) != []   # during the alert
    assert mta.clean_alerts(data, 500) == []   # after it ended


# --- website ---

def test_new_visitor_gets_setup_form():
    client = morning_app.app.test_client()
    response = client.get("/")
    assert response.status_code == 302
    assert "/setup" in response.headers["Location"]

def test_bad_zip_shows_error_and_saves_nothing():
    client = morning_app.app.test_client()
    response = client.post("/setup", data={"name": "Ajay", "zip": "1234", "trains": ["Q"]})
    assert b"ZIP code must be 5 digits" in response.data
    assert "Set-Cookie" not in response.headers
