from fastapi import FastAPI
from getpass import getpass
from psycopg.rows import dict_row
from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://solar-flare-pipeline.solar-flares.workers.dev"
    ],
    allow_methods=["GET"],
    allow_headers=["*"]
)

def connect_db():
    if os.environ.get("DATABASE_URL"):
        return psycopg.connect(os.environ["DATABASE_URL"])

    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=5432,
        dbname=os.environ.get("POSTGRES_DB", "solar_flares"),
        user=os.environ.get("POSTGRES_USER", "solar_user"),
        password=os.environ["POSTGRES_PASSWORD"]
    )

@app.get("/")
def home():
    return {"message": "Solar flare API"}

@app.get("/flares")
def get_flares(class_type: str | None = None, start_date: date | None = None, end_date: date | None = None):
    connection = connect_db()

    with connection.cursor(row_factory=dict_row) as cursor:
        query = "SELECT * FROM flares"
        conditions = []
        values = []

        if class_type is not None:
            conditions.append("class_type = %s")
            values.append(class_type)

        if start_date is not None:
            conditions.append("start_time >= (%s::date::timestamp AT TIME ZONE 'UTC')")
            values.append(start_date)

        if end_date is not None:
            conditions.append("start_time < ((%s::date + 1)::timestamp AT TIME ZONE 'UTC')")
            values.append(end_date)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        cursor.execute(query, values)
        flares = cursor.fetchall()

    connection.close()
    return flares

@app.get("/flares/{flare_id}")
def get_flare(flare_id: str):
    connection = connect_db()

    with connection.cursor(row_factory=dict_row) as cursor:
        cursor.execute("SELECT * FROM flares WHERE flare_id = %s", (flare_id,))
        flare = cursor.fetchone()

    connection.close()
    if flare is None:
        raise HTTPException(status_code=404, detail="Flare not found")
    return flare