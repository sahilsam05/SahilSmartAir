# SahilSmartAir

# SmartAir – IoT Room Air Quality Monitoring System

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
| ENS160 | Measures air-quality indicators, including TVOC and equivalent CO₂ |
| AHT21 | Measures temperature and humidity |
| Jumper wires | Connect the sensor module to the Raspberry Pi |

### Important note about CO₂ measurements

The ENS160 sensor provides an equivalent CO₂ (eCO₂) reading rather than directly measuring actual CO₂ concentration.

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

## How the System Will Work

The system is designed to work through the following process:

1. The ENS160 and AHT21 sensors collect environmental readings.
2. The Raspberry Pi 5 reads the sensor data using Python.
3. The readings are published through an MQTT communication service.
4. The FastAPI web application receives the incoming data.
5. The application processes the readings and stores them in the database.
6. Users can log in to the web application and view the latest readings.
7. Historical readings can be displayed using graphs to help users understand changes in their room environment.

## System Architecture

The application will follow an IoT architecture consisting of four main parts:

- **IoT Hardware:** Raspberry Pi 5 connected to the ENS160 and AHT21 sensors.
- **Communication:** MQTT used to transfer sensor readings between the Raspberry Pi and the web application.
- **Backend and Database:** FastAPI processes incoming readings and SQLite stores the collected information.
- **Frontend:** A web dashboard where users can log in and monitor their room's environmental conditions.

The web application will be deployed to AWS as part of the project requirements.

## Security

Security is an important part of this project.

The following security measures are planned:

- Secure communication using MQTT over TLS.
- Authentication for accessing the web application.
- Protection of sensitive credentials using environment variables.
- HTTPS encryption for communication with the hosted web application.
- Restricted access to MQTT topics.
