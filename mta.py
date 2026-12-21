# mta subway alerts -> status for each of the user's trains

import time
import requests

ALERTS_URL = "https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/camsys%2Fsubway-alerts.json"

ALL_TRAINS = ["1", "2", "3", "4", "5", "6", "7",
              "A", "C", "E", "B", "D", "F", "M",
              "G", "J", "Z", "L", "N", "Q", "R", "W"]


def get_alerts():
    # returns None if the feed is down so the page can say "unavailable"
    try:
        response = requests.get(ALERTS_URL, timeout=5)
        data = response.json()
    except (requests.RequestException, ValueError):
        return None
    return clean_alerts(data, time.time())


def clean_alerts(data, now):
    # the mta json is really big, so just keep what we need from the active alerts
    # {"type": "Delays", "trains": ["2", "3"], "text": "..."}
    alerts = []
    for entity in data.get("entity", []):
        alert = entity.get("alert", {})

        if not is_active(alert, now):
            continue

        alert_type = alert.get("transit_realtime.mercury_alert", {}).get("alert_type", "")

        trains = []
        for item in alert.get("informed_entity", []):
            if "route_id" in item:
                trains.append(item["route_id"])

        text = ""
        for translation in alert.get("header_text", {}).get("translation", []):
            if translation.get("language") == "en":
                text = translation.get("text", "")

        alerts.append({"type": alert_type, "trains": trains, "text": text})
    return alerts


def is_active(alert, now):
    # some alerts have no end time, those count as still going
    for period in alert.get("active_period", []):
        start = period.get("start", 0)
        end = period.get("end")
        if start <= now and (end is None or now <= end):
            return True
    return False


def get_train_status(alerts, train):
    # delays matter most, so return right away if we find one.
    # planned work only shows if there are no delays
    status = "Good Service"
    message = ""

    for alert in alerts:
        if train in alert["trains"]:
            if "Delay" in alert["type"]:
                return {"train": train, "status": "Delays", "message": alert["text"]}
            if alert["type"].startswith("Planned"):
                status = "Planned Work"
                message = alert["text"]

    return {"train": train, "status": status, "message": message}
