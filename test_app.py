from app import app

client = app.test_client()

def test_home():
    response = client.get("/")
    assert response.status_code == 200

def test_attendance():
    response = client.post("/", data={
        "module": "attendance",
        "a": 18,
        "b": 20
    })
    assert b"90.00%" in response.data

def test_grade():
    response = client.post("/", data={
        "module": "grade",
        "a": 85,
        "b": 100
    })
    assert b"85.00%" in response.data

def test_study():
    response = client.post("/", data={
        "module": "study",
        "a": 20,
        "b": 5
    })
    assert b"4.00 hours per day" in response.data

def test_invalid_input():
    response = client.post("/", data={
        "module": "grade",
        "a": 10,
        "b": 0
    })
    assert b"Please enter valid numbers" in response.data

def test_health():
    response = client.get("/health")
    assert response.json["status"] == "healthy"

def test_fractional_attendance():
    response = client.post("/", data={
        "module": "attendance",
        "a": "8.5",
        "b": "10"
    })
    assert b"Class counts must be whole numbers." in response.data