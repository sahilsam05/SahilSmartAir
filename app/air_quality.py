"""Rule-based indoor air-quality estimates for the SmartAir dashboard."""

from statistics import mean


QUALITY_LEVELS = (
    (90, "Excellent", "#39d98a", "Measured indicators are within the configured reference ranges."),
    (75, "Good", "#a3e635", "Most measured indicators are within reference ranges; review any listed warnings."),
    (55, "Moderate", "#facc15", "One or more measured indicators need attention."),
    (30, "Poor", "#fb923c", "Several measured indicators are outside reference ranges."),
    (0, "Very Poor", "#f87171", "Measured indicators show substantial issues that need attention."),
)

# Only the humidity, eCO2, TVOC and formaldehyde channels have scoring rules.
METRIC_WEIGHTS = {
    "humidity": 15,
    "co2": 25,
    "tvoc": 30,
    "formaldehyde": 30,
}

# The gas-sensor bands are the example classifications in Waveshare's TVOC
# sensor library, not regulatory limits. Formaldehyde's 80 ppb band corresponds
# approximately to the WHO 0.1 mg/m³ 30-minute guideline at 25 °C.
STATUS_SCORES = {"normal": 100, "elevated": 60, "concerning": 20}
CO2_TYPE_ACTUAL = 1
CO2_TYPE_ESTIMATED = 2
HISTORY_WINDOW = 30

SOURCES = [
    {
        "name": "Waveshare TVOC Sensor wiki",
        "url": "https://www.waveshare.com/wiki/TVOC_Sensor",
        "note": "Sensor output fields, units and equivalent-CO2 status.",
    },
    {
        "name": "Waveshare TVOC sensor example library",
        "url": "https://github.com/subhamgupta28/AutomataENV/blob/6c14fda66367a52f87cf0e0af072f8964ea9001f/src/tvoc_sensor.cpp",
        "note": "Vendor-attributed example classifications for eCO2, TVOC and formaldehyde; not regulatory limits.",
    },
    {
        "name": "WHO indoor air quality guidelines: selected pollutants",
        "url": "https://www.who.int/publications/i/item/9789289002134",
        "note": "Formaldehyde guideline: 0.1 mg/m³ over 30 minutes.",
    },
    {
        "name": "US EPA Mold Course: Humidity",
        "url": "https://www.epa.gov/mold/mold-course-chapter-2",
        "note": "Keep indoor relative humidity below 60%; ideally 30–50% where possible.",
    },
    {
        "name": "Bosch BME680",
        "url": "https://www.bosch-sensortec.com/en/products/environmental-sensors/gas-sensors/bme680",
        "note": "Gas resistance is a gas-sensor output, not a pollutant concentration.",
    },
]


def _measurement(value, unit, status, explanation, warning=None):
    return {
        "value": value,
        "unit": unit,
        "status": status,
        "explanation": explanation,
        "warning": warning,
    }


def _assess_measurements(reading):
    humidity = reading.get("humidity")
    if humidity is None:
        humidity_assessment = _measurement(
            None, "%", "unavailable", "The humidity sensor reading is unavailable."
        )
    elif humidity < 30:
        humidity_assessment = _measurement(
            humidity,
            "%",
            "informational",
            "Below the EPA's preferred 30–50% range; this rule set does not classify low humidity as an air-pollution concern.",
        )
    elif humidity >= 60:
        humidity_assessment = _measurement(
            humidity,
            "%",
            "concerning",
            "EPA guidance recommends keeping indoor relative humidity below 60%; 30–50% is ideal where possible.",
            "Relative humidity is at or above 60%, which can support moisture and mould problems.",
        )
    else:
        humidity_assessment = _measurement(
            humidity,
            "%",
            "normal",
            "This is below the EPA's 60% upper recommendation; 30–50% is the preferred range where possible."
            if humidity > 50
            else "This is within the EPA's preferred 30–50% range.",
        )

    tvoc = reading.get("tvoc")
    if tvoc is None:
        tvoc_assessment = _measurement(
            None, "mg/m³", "unavailable", "The Waveshare TVOC reading is unavailable."
        )
    elif tvoc >= 0.5:
        tvoc_assessment = _measurement(
            tvoc,
            "mg/m³",
            "concerning",
            "Above the Waveshare example library's 0.5 mg/m³ screening band; this is not a regulatory limit.",
            "TVOC is in the Waveshare example's high band.",
        )
    elif tvoc >= 0.3:
        tvoc_assessment = _measurement(
            tvoc,
            "mg/m³",
            "elevated",
            "At or above the Waveshare example library's 0.3 mg/m³ screening band; this is not a regulatory limit.",
            "TVOC is above the Waveshare example's lower screening band.",
        )
    else:
        tvoc_assessment = _measurement(
            tvoc,
            "mg/m³",
            "normal",
            "Below the Waveshare example library's 0.3 mg/m³ screening band; this is not a certification of safety.",
        )

    formaldehyde = reading.get("formaldehyde")
    if formaldehyde is None:
        formaldehyde_assessment = _measurement(
            None, "ppb", "unavailable", "The Waveshare formaldehyde reading is unavailable."
        )
    elif formaldehyde >= 100:
        formaldehyde_assessment = _measurement(
            formaldehyde,
            "ppb",
            "concerning",
            "Above the approximate 80 ppb equivalent of the WHO 0.1 mg/m³ 30-minute guideline and the Waveshare example's 100 ppb high band.",
            "Formaldehyde is above the approximate WHO reference level. A 10-second reading is not a 30-minute average.",
        )
    elif formaldehyde >= 80:
        formaldehyde_assessment = _measurement(
            formaldehyde,
            "ppb",
            "elevated",
            "At or above the approximate 80 ppb equivalent of the WHO 0.1 mg/m³ 30-minute guideline. A 10-second reading is not directly comparable to that average.",
            "Formaldehyde is near or above the WHO reference level; an individual 10-second reading is not a 30-minute average.",
        )
    else:
        formaldehyde_assessment = _measurement(
            formaldehyde,
            "ppb",
            "normal",
            "Below the approximate 80 ppb equivalent of the WHO 0.1 mg/m³ 30-minute guideline; short readings do not establish long-term safety.",
        )

    co2 = reading.get("co2")
    co2_type = reading.get("co2_type")
    if co2 is None:
        co2_assessment = _measurement(
            None, "ppm", "unavailable", "The CO₂/eCO₂ sensor reading is unavailable."
        )
        co2_assessment["measurement_type"] = "unavailable"
    elif co2_type == CO2_TYPE_ESTIMATED:
        if co2 >= 1500:
            status, warning = "concerning", "eCO₂ is in the Waveshare example's high band; this is an estimate, not measured CO₂."
        elif co2 >= 1000:
            status, warning = "elevated", "eCO₂ is above the Waveshare example's 1000 ppm screening band; this is an estimate, not measured CO₂."
        else:
            status, warning = "normal", None
        co2_assessment = _measurement(
            co2,
            "ppm",
            status,
            "Waveshare reports this value as equivalent CO₂ (eCO₂), estimated from gas response. Example bands are not regulatory ventilation limits.",
            warning,
        )
        co2_assessment["measurement_type"] = "estimated"
    elif co2_type == CO2_TYPE_ACTUAL:
        co2_assessment = _measurement(
            co2,
            "ppm",
            "not_assessed",
            "This is marked as measured CO₂. The configured Waveshare eCO₂ screening bands do not apply to an actual CO₂ sensor.",
        )
        co2_assessment["measurement_type"] = "actual"
    else:
        co2_assessment = _measurement(
            co2,
            "ppm",
            "unverified",
            "The stored sensor type is unknown. Do not interpret or threshold this as actual CO₂ or eCO₂ until verified.",
            "CO₂ measurement type is not verified.",
        )
        co2_assessment["measurement_type"] = "unverified"

    temperature = reading.get("temperature")
    pressure = reading.get("pressure")
    gas_resistance = reading.get("gas_resistance")
    if temperature is None:
        temperature_assessment = _measurement(
            None, "°C", "unavailable", "The temperature reading is unavailable."
        )
    elif 18 <= temperature <= 24:
        temperature_assessment = _measurement(
            temperature, "°C", "normal", "Within the dashboard's general 18–24°C room-comfort band. Personal comfort can vary."
        )
    elif 16 <= temperature < 18 or 24 < temperature <= 27:
        temperature_assessment = _measurement(
            temperature, "°C", "elevated", "Outside the dashboard's general 18–24°C room-comfort band. Consider adjusting heating or ventilation for comfort."
        )
    else:
        temperature_assessment = _measurement(
            temperature, "°C", "concerning", "Well outside the dashboard's general 18–24°C room-comfort band. Check room heating, cooling and sensor placement."
        )

    measurements = {
        "temperature": temperature_assessment,
        "humidity": humidity_assessment,
        "pressure": _measurement(
            pressure,
            "hPa",
            "informational" if pressure is not None else "unavailable",
            "Barometric pressure is environmental context, not a direct measure of indoor pollution.",
        ),
        "gas_resistance": _measurement(
            gas_resistance,
            "Ω",
            "informational" if gas_resistance is not None else "unavailable",
            "BME680 gas resistance is a broad, baseline-dependent sensor response; it does not identify or quantify a pollutant.",
        ),
        "tvoc": tvoc_assessment,
        "formaldehyde": formaldehyde_assessment,
        "co2": co2_assessment,
    }
    return measurements


def calculate_co2_score(reading):
    """Return a separate 0-100 screening score for verified estimated CO2."""
    co2 = reading.get("co2")
    co2_type = reading.get("co2_type")

    if co2 is None or co2_type != CO2_TYPE_ESTIMATED:
        return {
            "score": None,
            "status": "Unavailable",
            "value": co2,
            "unit": "ppm",
            "measurement_type": "estimated",
            "message": "A verified eCO2 reading is required for this estimate.",
        }

    if co2 < 600:
        score, status = 100, "Excellent"
    elif co2 < 800:
        score, status = 90, "Good"
    elif co2 < 1000:
        score, status = 75, "Moderate"
    elif co2 < 1500:
        score, status = 50, "Poor"
    elif co2 < 2000:
        score, status = 25, "Very Poor"
    else:
        score, status = 10, "Critical"

    return {
        "score": score,
        "status": status,
        "value": co2,
        "unit": "ppm",
        "measurement_type": "estimated",
        "message": "This is sensor-estimated equivalent CO2 (eCO2), not a direct CO2 measurement. The score uses application-defined screening bands.",
    }


def _metric_value(reading, metric):
    if metric == "co2":
        if reading.get("co2_type") != CO2_TYPE_ESTIMATED:
            return None
        return reading.get("co2")
    return reading.get(metric)


def _trend_direction(metric, previous, recent):
    if metric == "humidity":
        previous_distance = max(30 - previous, 0, previous - 60)
        recent_distance = max(30 - recent, 0, recent - 60)
        if abs(recent_distance - previous_distance) < 3:
            return "stable"
        baseline = max(previous_distance, 1)
        change = (recent_distance - previous_distance) / baseline
    else:
        if previous == 0:
            return "stable"
        change = (recent - previous) / abs(previous)
    if abs(change) < 0.1:
        return "stable"
    if metric == "humidity":
        return "worsening" if change > 0 else "improving"
    return "worsening" if change > 0 else "improving"


def _historical_analysis(history):
    if len(history) < 10:
        return {
            "available": False,
            "message": "At least 10 stored readings are needed to compare recent and previous conditions.",
            "trends": [],
            "recurring_issues": [],
        }

    window_size = min(HISTORY_WINDOW, len(history) // 2)
    recent = history[:window_size]
    previous = history[window_size : window_size * 2]
    if len(recent) < 5 or len(previous) < 5:
        return {
            "available": False,
            "message": "At least five readings in both the recent and previous windows are needed to report a trend.",
            "trends": [],
            "recurring_issues": [],
        }

    metric_labels = {
        "humidity": ("Humidity", "%"),
        "tvoc": ("TVOC", "mg/m³"),
        "formaldehyde": ("Formaldehyde", "ppb"),
        "co2": ("eCO₂", "ppm"),
    }
    trends = []
    for metric, (label, unit) in metric_labels.items():
        old_values = [
            _metric_value(item, metric)
            for item in previous
            if _metric_value(item, metric) is not None
        ]
        new_values = [
            _metric_value(item, metric)
            for item in recent
            if _metric_value(item, metric) is not None
        ]
        if len(old_values) < 5 or len(new_values) < 5:
            continue
        old_average = mean(old_values)
        new_average = mean(new_values)
        trends.append(
            {
                "measurement": metric,
                "label": label,
                "unit": unit,
                "previous_average": round(old_average, 3),
                "recent_average": round(new_average, 3),
                "direction": _trend_direction(metric, old_average, new_average),
                "samples_per_window": min(len(old_values), len(new_values)),
            }
        )

    recent_issue_samples = recent[:HISTORY_WINDOW]
    recurring_issues = []
    for metric in ("humidity", "tvoc", "formaldehyde", "co2"):
        issue_count = 0
        valid_count = 0
        for item in recent_issue_samples:
            value = _metric_value(item, metric)
            if value is None:
                continue
            valid_count += 1
            assessment = _assess_measurements(item)[metric]
            if assessment["status"] in ("elevated", "concerning"):
                issue_count += 1
        if valid_count >= 5 and issue_count / valid_count >= 0.6:
            recurring_issues.append(
                {
                    "measurement": metric,
                    "affected_readings": issue_count,
                    "readings_checked": valid_count,
                    "message": f"{metric.replace('_', ' ').capitalize()} was elevated or concerning in at least 60% of the recent readings.",
                }
            )

    return {
        "available": bool(trends),
        "message": (
            "Recent averages are compared with the preceding window; direction is descriptive, not a safety certification."
            if trends
            else "There are not enough readings for supported measurements in both comparison windows."
        ),
        "trends": trends,
        "recurring_issues": recurring_issues,
    }


def assess_air_quality(reading, history=None):
    """Return a transparent, application-generated estimate and explanations."""
    history = history or []
    measurements = _assess_measurements(reading)
    scored_metrics = [
        (key, measurements[key])
        for key in METRIC_WEIGHTS
        if measurements[key]["status"] in STATUS_SCORES
    ]

    if scored_metrics:
        total_weight = sum(METRIC_WEIGHTS[key] for key, _ in scored_metrics)
        score = round(
            sum(
                METRIC_WEIGHTS[key] * STATUS_SCORES[measurement["status"]]
                for key, measurement in scored_metrics
            )
            / total_weight
        )
        concerning_count = sum(
            measurement["status"] == "concerning"
            for _, measurement in scored_metrics
        )
        if concerning_count:
            score = min(score, {1: 74, 2: 54}.get(concerning_count, 29))
        quality_level = next(level for level in QUALITY_LEVELS if score >= level[0])
        status = quality_level[1]
        color = quality_level[2]
        summary = quality_level[3]
    else:
        score = None
        status = "Unavailable"
        color = "#8290a5"
        summary = "An overall estimate is unavailable because no supported measurements are available."

    warnings = []
    recommendations = []
    for metric, assessment in measurements.items():
        if assessment["warning"]:
            warnings.append(
                {
                    "measurement": metric,
                    "message": assessment["warning"],
                    "status": assessment["status"],
                }
            )

    humidity = reading.get("humidity")
    if humidity is not None and humidity >= 60:
        recommendations.append(
            {
                "measurement": "humidity",
                "title": "Reduce excess moisture",
                "text": "Improve ventilation and investigate moisture sources such as cooking, showers, dryers, leaks or condensation.",
            }
        )
    tvoc = reading.get("tvoc")
    if tvoc is not None and tvoc >= 0.3:
        recommendations.append(
            {
                "measurement": "tvoc",
                "title": "Ventilate and check VOC sources",
                "text": "Bring in fresh air where practical and check recent use of cleaning products, paints, fragrances or other solvent-containing materials.",
            }
        )
    formaldehyde = reading.get("formaldehyde")
    if formaldehyde is not None and formaldehyde >= 80:
        recommendations.append(
            {
                "measurement": "formaldehyde",
                "title": "Ventilate and check formaldehyde sources",
                "text": "Increase ventilation where practical and investigate possible sources such as new furniture, pressed-wood products or building materials.",
            }
        )
    if (
        reading.get("co2_type") == CO2_TYPE_ESTIMATED
        and reading.get("co2") is not None
        and reading["co2"] >= 1000
    ):
        recommendations.append(
            {
                "measurement": "co2",
                "title": "Increase fresh-air ventilation",
                "text": "Bring in outdoor air where practical. This sensor reports eCO₂ inferred from gas response, not actual CO₂, so use it as a rough ventilation prompt rather than a CO₂ measurement.",
            }
        )

    unavailable = [
        name
        for name, measurement in measurements.items()
        if measurement["status"] == "unavailable"
    ]
    if unavailable:
        warnings.append(
            {
                "measurement": "sensors",
                "message": "Unavailable readings: " + ", ".join(unavailable) + ". The estimate is limited to available measurements.",
                "status": "unavailable",
            }
        )

    warning_rank = {"concerning": 0, "elevated": 1, "unverified": 2, "unavailable": 3}
    warnings.sort(key=lambda warning: warning_rank.get(warning["status"], 4))
    historical = _historical_analysis(history)
    co2_score = calculate_co2_score(reading)

    return {
        "score": score,
        "co2_score": co2_score,
        "status": status,
        "color": color,
        "summary": summary,
        "score_explanation": (
            "Application-generated estimate, not an official air-quality index or a certification that a room is safe. "
            "It combines only available humidity, TVOC, formaldehyde and verified eCO₂ assessments; sensor weights and mappings are documented in the application."
        ),
        "coverage": {
            "available_scored_measurements": len(scored_metrics),
            "total_scored_measurements": len(METRIC_WEIGHTS),
            "limited": len(scored_metrics) < len(METRIC_WEIGHTS),
        },
        "measurements": measurements,
        "warnings": warnings,
        "recommendations": recommendations,
        "historical": historical,
        "sources": SOURCES,
    }
