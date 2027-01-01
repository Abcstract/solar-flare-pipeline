from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

# Test 1: Check that the home endpoint returns its message
def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Solar flare API"}


# Test 2: Check that the flares endpoint returns a list
def test_get_flares():
    response = client.get("/flares")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test 3: Retrieve a flare by its ID
def test_get_flare_by_id():
    response = client.get("/flares/2026-11-05T18:21:00-FLR-001")

    assert response.status_code == 200
    assert response.json()["flare_id"] == "2026-11-05T18:21:00-FLR-001"


# Test 4: Return a 404 when a flare ID does not exist
def test_missing_flare():
    response = client.get("/flares/not-a-real-id")

    assert response.status_code == 404
    assert response.json() == {"detail": "Flare not found"}


# Test 5: Check that returned flares match the class filter
def test_filter_by_class():
    response = client.get("/flares?class_type=M3.5")

    assert response.status_code == 200

    for flare in response.json():
        assert flare["class_type"] == "M3.5"


# Test 6: Reject an invalid date
def test_invalid_date():
    response = client.get("/flares?start_date=not-a-date")

    assert response.status_code == 422