from extract import process_flares


# Test 1: Calculate duration and time to peak
def test_duration_and_time_to_peak():
    flare = {
        "flrID": "test-flare",
        "beginTime": "2026-11-05T18:21Z",
        "peakTime": "2026-11-05T18:33Z",
        "endTime": "2026-11-05T18:41Z"
    }

    result = process_flares([flare])

    assert len(result) == 1
    assert result[0]["duration_minutes"] == 20.0
    assert result[0]["time_to_peak_minutes"] == 12.0


# Test 2: Handle a missing peak time
def test_missing_peak_time():
    flare_without_peak = {
        "flrID": "test-flare-2",
        "beginTime": "2026-11-05T18:21Z",
        "endTime": "2026-11-05T18:41Z"
    }

    result = process_flares([flare_without_peak])

    assert len(result) == 1
    assert result[0]["duration_minutes"] == 20.0
    assert result[0]["time_to_peak_minutes"] is None


# Test 3: Skip a flare with a missing ID
def test_missing_flare_id():
    flare_without_id = {
        "beginTime": "2026-11-05T18:21Z",
        "endTime": "2026-11-05T18:41Z"
    }

    result = process_flares([flare_without_id])

    assert len(result) == 0


# Test 4: Skip an invalid flare and keep a valid one
def test_invalid_flare():
    invalid_flare = {
        "flrID": "invalid-flare",
        "beginTime": "not a date"
    }

    flare = {
        "flrID": "test-flare",
        "beginTime": "2026-11-05T18:21Z",
        "peakTime": "2026-11-05T18:33Z",
        "endTime": "2026-11-05T18:41Z"
    }

    result = process_flares([invalid_flare, flare])

    assert len(result) == 1
    assert result[0]["flare_id"] == "test-flare"