# main flask app, run with python app.py

import uuid
from datetime import datetime

from flask import Flask, render_template, request, redirect, make_response

import db
import weather
import mta

app = Flask(__name__)
db.create_table()


def check_form(name, zip_code, trains):
    errors = []
    if name == "":
        errors.append("Please enter your name.")
    if not weather.is_valid_zip(zip_code):
        errors.append("ZIP code must be 5 digits.")
    elif weather.get_location(zip_code) is None:
        errors.append("Couldn't find that ZIP code.")
    if len(trains) == 0:
        errors.append("Pick at least one train.")
    for train in trains:
        if train not in mta.ALL_TRAINS:
            errors.append(train + " is not a real train line.")
    return errors


def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"


def current_user():
    # the cookie only holds a random id, the actual info is in the database
    user_id = request.cookies.get("user_id")
    if user_id is None:
        return None
    return db.get_user(user_id)


@app.route("/")
def brief():
    user = current_user()
    if user is None:
        return redirect("/setup")

    # weather
    location = weather.get_location(user["zip"])
    forecast = None
    advice = None
    if location is not None:
        forecast = weather.get_weather(location["lat"], location["lon"])
    if forecast is not None:
        advice = weather.get_advice(forecast["temp"], forecast["rain_chance"])

    # trains
    alerts = mta.get_alerts()
    train_statuses = None
    if alerts is not None:
        train_statuses = []
        for train in user["trains"]:
            train_statuses.append(mta.get_train_status(alerts, train))

    return render_template(
        "brief.html",
        user=user,
        greeting=get_greeting(),
        today=datetime.now().strftime("%A, %B %d"),
        location=location,
        forecast=forecast,
        advice=advice,
        trains=train_statuses,
    )


@app.route("/setup", methods=["GET", "POST"])
def setup():
    if request.method == "GET":
        return render_template("form.html", page="setup", name="", zip_code="",
                               trains=[], all_trains=mta.ALL_TRAINS, errors=[])

    name = request.form.get("name", "").strip()
    zip_code = request.form.get("zip", "").strip()
    trains = request.form.getlist("trains")

    errors = check_form(name, zip_code, trains)
    if len(errors) > 0:
        # show the form again with what they typed so they dont lose it
        return render_template("form.html", page="setup", name=name, zip_code=zip_code,
                               trains=trains, all_trains=mta.ALL_TRAINS, errors=errors)

    user_id = str(uuid.uuid4())
    db.save_user(user_id, name, zip_code, trains)

    # remember them for a year so they dont need a password
    response = make_response(redirect("/"))
    response.set_cookie("user_id", user_id, max_age=60 * 60 * 24 * 365)
    return response


@app.route("/settings", methods=["GET", "POST"])
def settings():
    user = current_user()
    if user is None:
        return redirect("/setup")

    if request.method == "GET":
        return render_template("form.html", page="settings", name=user["name"],
                               zip_code=user["zip"], trains=user["trains"],
                               all_trains=mta.ALL_TRAINS, errors=[])

    name = request.form.get("name", "").strip()
    zip_code = request.form.get("zip", "").strip()
    trains = request.form.getlist("trains")

    errors = check_form(name, zip_code, trains)
    if len(errors) > 0:
        return render_template("form.html", page="settings", name=name, zip_code=zip_code,
                               trains=trains, all_trains=mta.ALL_TRAINS, errors=errors)

    # same id as before, so this updates their row instead of making a new one
    db.save_user(request.cookies.get("user_id"), name, zip_code, trains)
    return redirect("/")


if __name__ == "__main__":
    # port 5001 because macs use 5000 for airplay already
    app.run(debug=True, port=5001)
