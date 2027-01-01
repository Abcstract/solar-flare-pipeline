# Solar Flare Pipeline

A solar flare dashboard powered by a Python data pipeline. The pipeline retrieves data from NASA, processes it, and stores it in PostgreSQL. A FastAPI backend serves the data to a Svelte frontend.
https://solar-flare-pipeline.solar-flares.workers.dev

## Technologies

- Python and Requests
- PostgreSQL and Psycopg
- FastAPI
- Svelte
- Neon, Render, and Cloudflare

## Features

- Retrieve and process NASA solar flare data
- Calculate flare duration and time to peak
- Filter flares by class and date
- View details for an individual flare
