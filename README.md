# SahilSmartAir

## Accessible GitHub link

https://github.com/sahilsam05/SahilSmartAir/

## About the Project

SmartAir is an individual IoT project I am developing as part of my Software Development course at Dundalk Institute of Technology.

The aim of the project is to create a room air-quality monitoring system that can collect environmental readings using sensors connected to a Raspberry Pi 5. These readings will then be sent to a web application where users can view the current conditions in a room.

I wanted to build something practical that could be useful in everyday life, particularly for monitoring indoor environments such as bedrooms, offices and study spaces.

The system will monitor air quality, temperature and humidity, allowing users to get a better understanding of their indoor environment.

## Main Features

The planned features include:

- Monitoring equivalent CO₂ (eCO₂) levels.
- Measuring temperature.
- Measuring humidity.
- Monitoring TVOC (Total Volatile Organic Compounds).
- Displaying sensor readings through a web dashboard.
- Storing historical readings in a database.
- Displaying graphs to show changes in environmental conditions over time.
- Providing warnings when readings reach certain thresholds.
- Secure access to the web application.

## Hardware

The hardware being used for this project includes:

| Component | Purpose |
|---|---|
| Raspberry Pi 5 | Main IoT device used to collect and process sensor data |
| BME680 | Measures temperature, relative humidity, barometric pressure and gas resistance |
| Waveshare TVOC sensor | Reports TVOC, formaldehyde (CH₂O) and equivalent CO₂ (eCO₂) over UART |
| Jumper wires | Connect the sensors to the Raspberry Pi |

### Important note about CO₂ measurements

The Waveshare TVOC sensor reports equivalent CO₂ (eCO₂) inferred from its gas response rather than directly measuring actual CO₂ concentration.

The project will therefore display eCO₂ readings and clearly identify them as estimates. It should not be treated as a direct measurement of real CO₂ levels.

## Technologies

The following technologies are planned for the application:

| Technology | Usage |
|---|---|
| Python | Main programming language |
| FastAPI | Backend and web application |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Interactive dashboard features and graphs |
| SQLite | Database for storing sensor readings |
| MQTT | Communication between the IoT device and web server |
| AWS | Hosting the web application |
| Apache / Nginx | Web server |
| GitHub | Version control and project development |

## How the System Works

1. The BME680 and Waveshare TVOC sensor collect environmental readings.
2. The FastAPI application's Python collector reads both sensors on the Raspberry Pi every 10 seconds.
3. SQLAlchemy stores the readings in the existing SQLite database.
4. An administrator signs in to view current readings, historical charts and the authenticated air-quality assessment.

## System Architecture

The current application consists of:

- **IoT Hardware:** Raspberry Pi 5 connected to the BME680 and Waveshare TVOC sensor.
- **Sensor collection:** Python sensor drivers are called by the FastAPI application's collector.
- **Backend and Database:** FastAPI and SQLAlchemy use SQLite for current and historical readings.
- **Frontend:** An authenticated HTML, CSS and JavaScript dashboard displays sensor data and assessments.

## Security

Security is an important part of this project.

The following security measures are planned:

- Secure communication using MQTT over TLS.
- Authentication for accessing the web application.
- Protection of sensitive credentials using environment variables.
- HTTPS encryption for communication with the hosted web application.
- Restricted access to MQTT topics.

## Indoor air-quality assessment

The authenticated `GET /api/air-quality` endpoint returns the latest sensor assessments, measurement-linked recommendations and historical comparisons. It uses existing SQLite readings and requires the same administrator session as `/api/readings`.

The score is an application-generated estimate, not an official air-quality index and not a certification that a room is safe. It scores only available humidity, verified eCO₂, TVOC and formaldehyde readings. Missing or unverified channels are excluded rather than counted as normal, and the response and dashboard show when coverage is limited. Temperature, pressure and BME680 gas resistance are provided for context and do not contribute to the score.

### Assessment rules and references

- **Humidity:** values at or above 60% RH are flagged, following the [US EPA humidity guidance](https://www.epa.gov/mold/mold-course-chapter-2), which recommends keeping indoor humidity below 60% and ideally between 30% and 50%.
- **Formaldehyde:** the sensor reports ppb. The application flags readings at 80 ppb and above against the approximate 80 ppb equivalent of the [WHO 0.1 mg/m³, 30-minute guideline](https://www.who.int/publications/i/item/9789289002134). Each database sample is taken every 10 seconds, so an individual reading is not a comparable 30-minute average.
- **TVOC and eCO₂:** Waveshare's TVOC sensor reports TVOC in mg/m³ and equivalent CO₂ in ppm. The application uses the bands in the [Waveshare sensor example library](https://github.com/subhamgupta28/AutomataENV/blob/6c14fda66367a52f87cf0e0af072f8964ea9001f/src/tvoc_sensor.cpp): TVOC 0.3/0.5 mg/m³ and eCO₂ 1000/1500 ppm. These are vendor example screening bands, not regulatory or health-based limits. The module estimates eCO₂ from gas response; it does not directly measure CO₂.
- A normal/elevated/concerning assessment maps to 100/60/20 points. The scored weights are humidity 15%, eCO₂ 25%, TVOC 30% and formaldehyde 30%; missing or unverified channels are excluded and surfaced as limited coverage. To keep one severe result from being hidden by normal results elsewhere, the score is capped at 74 for one concerning measurement, 54 for two, and 29 for three or more. Score bands are Excellent (90–100), Good (75–89), Moderate (55–74), Poor (30–54) and Very Poor (0–29). These score mappings and weights are SmartAir heuristics, not an official index.
- Gas resistance is a broad, baseline-dependent sensor response, and pressure is barometric context. Neither is represented as a pollutant measurement. Temperature comfort also depends on the room and occupants, so the app does not set a universal air-quality threshold for it.
- The dashboard compares the latest five or more readings with a preceding window and reports recurring flagged conditions only when at least 60% of the recent readings trigger a supported rule. It avoids direction claims when there is not enough history.

### Testing with collected readings

Run the focused assessment tests with:

```bash
python -m unittest test_air_quality
```




To try it with the Raspberry Pi's real readings, start the existing FastAPI application as usual, sign in to the dashboard, and leave the sensor collector running. New Waveshare readings are stored with their verified eCO₂ type; the overview refreshes from the authenticated endpoint, and trend comparisons become available after sufficient historical samples have been collected. No sample readings need to be inserted manually. Older rows with an unverified CO₂ type are displayed as unverified rather than treated as measured CO₂.
