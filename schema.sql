CREATE TABLE flares (
    flare_id TEXT PRIMARY KEY,
    start_time TIMESTAMPTZ,
    peak_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    class_type TEXT,
    active_region INTEGER,
    source_location TEXT,
    nasa_link TEXT,
    duration_minutes DOUBLE PRECISION,
    time_to_peak_minutes DOUBLE PRECISION
);