# Personalized Morning Brief

Ajaysinh Jhala - CSCI 39531 Automation Engineering - Hunter College - Fall 2026

## What it does

Before leaving home, a lot of people (including me) check a weather app and then the MTA app to see if their trains are running. Morning Brief puts all of that on one page.

You enter your name, ZIP code, and subway lines once. After that, every time you open the site it shows:

- Today's weather for your ZIP code (current temps, high and low, chance of rain)
- Whether you should bring an umbrella or wear a jacket
- The status of each of your trains: Good Service, Delays, or Planned Work

No password is needed here. The site remembers you with a cookie, and theres a settings page to change your name, ZIP, or trains.

## The manual process this replaces

1. Open a weather app and check the temperature and chance of rain
2. Decide if you need an umbrella or jacket
3. Open the MTA app and look up your train lines
4. Read through the alerts to figure out if there are delays

## Features

Done:

- Setup form for name, ZIP code, and train lines
- Remembers the user with a cookie (no password)
- Settings page to edit your info
- Weather with an umbrella and jacket recommendation
- Live status for each selected train
- Input checking (ZIP must be 5 digits and real, and at least one train has to be picked)
- If an API is down, only that section says "unavailable" and the rest of the page still works

Not done yet (future goals):

- News headlines for your area
- Quote of the day

## How it works

Every time the page is opened, the site does these steps:

1. Cleaning - the ZIP has to be 5 digits and has to exist, and the trains have to be real lines
2. Parsing - pull the temperature and rain chance from the weather data, and the alerts from the MTA data
3. Filtering - keep only the MTA alerts that are active right now and match the user's trains
4. Computing - umbrella if the chance of rain is 50% or more, jacket if it's under 50 F
5. Formatting - show everything on one web page

Train status rules: if any active alert for a train is a delay, it shows Delays. If not, but there's planned work, it shows Planned Work. Otherwise it shows Good Service.

## APIs used (no API keys needed)

- Zippopotam.us - turns a ZIP code into a location (https://api.zippopotam.us)
- Open-Meteo - weather forecast (https://open-meteo.com/en/docs)
- MTA subway alerts feed - live service alerts (https://api.mta.info)

## Install and run

You need Python 3. In a terminal:

1. Go into the project folder: cd morning-brief
2. Make a virtual environment: python3 -m venv venv
3. Turn it on: source venv/bin/activate
4. Install the libraries: pip install -r requirements.txt
5. Start the site: python app.py
6. Open http://127.0.0.1:5001 in your browser

The database file (morning_brief.db) gets made automatically the first time you run it

## Running the tests

With the venv  on, run python -m pytest

The tests check the umbrella and jacket rules, ZIP checking, the train status rules, and that new visitors get the setup form

## Project files

- app.py - Flask routes: brief page, setup, and settings
- weather.py - ZIP lookup, weather, and the umbrella and jacket rules
- mta.py - MTA alerts and train status
- db.py - saving and loading users (SQLite)
- templates folder - the HTML pages
- static/style.css - styling
- tests folder - the tests

## Tools

Python, Flask, requests, SQLite, pytest, Git and GitHub

## Future ideas

- News headlines and a quote of the day
- Hosting it online so it works from a phone
- Sending the brief by email or text every morning
- Bus routes, LIRR, and MetroNorth
