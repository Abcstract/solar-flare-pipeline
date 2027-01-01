import os
import logging
import requests
import psycopg
from datetime import datetime, timedelta, timezone

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

url = "https://ccmc.gsfc.nasa.gov/DONKI-API/get/FLR"

def process_flares(flares):
    processed_flares = []

    for flare in flares:
        if not flare.get("flrID"):
            print("Skipping flare: missing flare ID")
            continue

        try:
            start = None
            if flare.get("beginTime") is not None:
                start = datetime.fromisoformat(flare["beginTime"])
        
            end = None
            if flare.get("endTime") is not None:
                end = datetime.fromisoformat(flare["endTime"])
        
            peak = None
            if flare.get("peakTime") is not None:
                peak = datetime.fromisoformat(flare["peakTime"])

            #Check timestamp order
            if start is not None and end is not None and end < start:
                raise ValueError("End time is before start time")

            if start is not None and peak is not None and peak < start:
                raise ValueError("Peak time is before start time")

            if peak is not None and end is not None and peak > end:
                raise ValueError("Peak time is after end time")
        
            duration = None
            if start is not None and end is not None:
                duration = (end - start).total_seconds() / 60
        
            timeToPeak = None
            if start is not None and peak is not None:
                timeToPeak = (peak - start).total_seconds() / 60
        except (ValueError, TypeError) as error:
            print("Skipping flare:", flare["flrID"], "-", error)
            continue

        processedFlare = {
            "flare_id": flare.get("flrID"),
            "start_time": flare.get("beginTime"),
            "peak_time": flare.get("peakTime"),
            "end_time": flare.get("endTime"),
            "class_type": flare.get("classType"),
            "active_region": flare.get("activeRegionNum"),
            "source_location": flare.get("sourceLocation"),
            "nasa_link": flare.get("link"),
            "duration_minutes": duration,
            "time_to_peak_minutes": timeToPeak
        }

        processed_flares.append(processedFlare)

    return processed_flares

def main():
    today = datetime.now(timezone.utc).date()
    startDate = today - timedelta(days=7)

    dates = {
        "startDate": startDate.isoformat(),
        "endDate": today.isoformat()
    }

    try:
        response = requests.get(url, dates, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        print("Could not retrieve data from NASA:", error)
        raise SystemExit(1)

    if response.content.strip():
        try:
            flares = response.json()
        except requests.exceptions.JSONDecodeError:
            print("NASA returned a response that is not valid JSON.")
            raise SystemExit(1)
    else:
        flares = []

    if not isinstance(flares, list):
        print("NASA returned JSON, but it was not in list format.")
        raise SystemExit(1)

    processed_flares = process_flares(flares)

    if os.environ.get("DATABASE_URL"):
        connection = psycopg.connect(os.environ["DATABASE_URL"])
    else:
        password = os.environ["POSTGRES_PASSWORD"]

        connection = psycopg.connect(
            host=os.environ.get("POSTGRES_HOST", "localhost"),
            port=5432,
            dbname=os.environ.get("POSTGRES_DB", "solar_flares"),
            user=os.environ.get("POSTGRES_USER", "solar_user"),
            password=password
        )

    with connection.cursor() as cursor:
        for flare in processed_flares:
            cursor.execute(
                """
                INSERT INTO flares (
                    flare_id,
                    start_time,
                    peak_time,
                    end_time,
                    class_type,
                    active_region,
                    source_location,
                    nasa_link,
                    duration_minutes,
                    time_to_peak_minutes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (flare_id) DO UPDATE SET
                    start_time = EXCLUDED.start_time,
                    peak_time = EXCLUDED.peak_time,
                    end_time = EXCLUDED.end_time,
                    class_type = EXCLUDED.class_type,
                    active_region = EXCLUDED.active_region,
                    source_location = EXCLUDED.source_location,
                    nasa_link = EXCLUDED.nasa_link,
                    duration_minutes = EXCLUDED.duration_minutes,
                    time_to_peak_minutes = EXCLUDED.time_to_peak_minutes
                """,
                (
                    flare["flare_id"],
                    flare["start_time"],
                    flare["peak_time"],
                    flare["end_time"],
                    flare["class_type"],
                    flare["active_region"],
                    flare["source_location"],
                    flare["nasa_link"],
                    flare["duration_minutes"],
                    flare["time_to_peak_minutes"]
                )
            )

    connection.commit()
    connection.close()

if __name__ == "__main__":
    main()