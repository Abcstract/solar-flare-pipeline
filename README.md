# Solar Flare Pipeline

A solar flare dashboard powered by a Python data pipeline. The pipeline retrieves data from NASA, processes it, and stores it in PostgreSQL. A FastAPI backend serves the data to a Svelte frontend.

**Link:** https://solar-flare-pipeline.solar-flares.workers.dev

## Technologies

- Python and Requests
- PostgreSQL and Psycopg
- FastAPI
- Svelte
- Neon, Render, and Cloudflare
- GitHub Actions

## Features

- Retrieve and process NASA solar flare data
- Calculate flare duration and time to peak
- Filter flares by class and date
- View details for an individual flare

## How It Works

1. A GitHub Actions workflow is scheduled to run the Python pipeline hourly.
2. The pipeline retrieves recent solar flare data from NASA's DONKI API.
3. It validates and processes the data, calculates duration and time to peak, and stores the results in a Neon PostgreSQL database.
4. A FastAPI backend hosted on Render retrieves the data from the database.
5. A Svelte frontend hosted on Cloudflare displays the data and lets users filter it.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Abcstract/solar-flare-pipeline.git
cd solar-flare-pipeline
```

### 2. Install Python dependencies

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Set up PostgreSQL with Podman

Make sure Podman is installed and running. On macOS, start its virtual machine with:

```bash
podman machine start
```

Choose a database password and enter it when prompted:

```bash
read -s POSTGRES_PASSWORD
export POSTGRES_PASSWORD
```

The password won’t appear as you type. This stores it in an environment variable for the current terminal.

Create and start a PostgreSQL container:

```bash
podman run -d \
  --name solar-postgres \
  -e POSTGRES_USER=solar_user \
  -e POSTGRES_DB=solar_flares \
  -e POSTGRES_PASSWORD \
  -p 5432:5432 \
  -v solar-postgres-data:/var/lib/postgresql/data \
  docker.io/library/postgres:16
```

Create the table using the schema in this repository:

```bash
podman exec -i solar-postgres psql -U solar_user -d solar_flares < schema.sql
```

Keep this terminal open for the pipeline and API commands below. If you open another terminal to run either one, set and export `POSTGRES_PASSWORD` there too.

The app uses these local settings by default. Alternatively, set `DATABASE_URL` to connect to another PostgreSQL database, such as Neon. If `DATABASE_URL` is set, it takes priority over the local settings. Keep credentials out of the repository.

### 4. Run the pipeline

With your database configured, run the pipeline to fetch and store recent flares:

```bash
python extract.py
```

### 5. Start the API

```bash
uvicorn api:app --reload
```

The API will be available at http://127.0.0.1:8000. You can explore its endpoints at http://127.0.0.1:8000/docs.

### 6. Start the frontend

Open another terminal in the project root:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, typically http://localhost:5173.

By default, the frontend connects to the local API at http://127.0.0.1:8000. To use a different API, set `VITE_API_URL` before starting the frontend.

## Testing

Run the tests from the project root:

```bash
python -m pytest
```

The transformation tests run without a database. The API tests require a configured PostgreSQL database.

The flare-by-ID test expects `2026-11-05T18:21:00-FLR-001` to exist in the database. It may fail if that record is missing.

## API

- `GET /flares` — Returns stored flares. Supports optional `class_type`, `start_date`, and `end_date` query parameters.
- `GET /flares/{flare_id}` — Returns one flare by its ID.

For example:

```text
GET /flares?class_type=M3.5&start_date=2026-11-01&end_date=2026-11-30
```

When running the API locally, visit http://127.0.0.1:8000/docs for interactive API documentation.
