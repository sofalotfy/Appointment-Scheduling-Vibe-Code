from datetime import date, timedelta

DAY = (date.today() + timedelta(days=1)).isoformat()


def test_days_contract_shape(client):
    res = client.get("/api/days")
    assert res.status_code == 200
    body = res.json()
    assert set(body.keys()) == {"days"}
    for entry in body["days"]:
        assert set(entry.keys()) == {"date", "available_slots"}


def test_slots_contract_shape(client):
    res = client.get(f"/api/days/{DAY}/slots")
    assert res.status_code == 200
    assert set(res.json().keys()) == {"date", "slots"}


def test_book_201_contract_shape(client):
    res = client.post(
        "/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"}
    )
    assert res.status_code == 201
    body = res.json()
    assert set(body.keys()) == {"message", "appointment"}
    assert set(body["appointment"].keys()) == {"name", "date", "time"}


def test_book_409_confirmation_contract_shape(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post(
        "/api/book", json={"name": "Alice", "date": DAY, "time": "10:00"}
    )
    assert res.status_code == 409
    body = res.json()
    assert set(body.keys()) == {"detail", "reschedule_required", "existing"}
    assert set(body["existing"].keys()) == {"name", "date", "time"}


def test_book_409_taken_contract_shape(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post(
        "/api/book", json={"name": "Bob", "date": DAY, "time": "09:00"}
    )
    assert res.status_code == 409
    assert res.json() == {"detail": "That time slot is already taken"}


def test_reschedule_contract_shape(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post(
        "/api/reschedule", json={"name": "Alice", "date": DAY, "time": "10:00"}
    )
    assert res.status_code == 200
    body = res.json()
    assert set(body.keys()) == {"message", "appointment"}


def test_cancel_contract_shape(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post("/api/cancel", json={"name": "Alice"})
    assert res.status_code == 200
    assert res.json() == {"message": "Appointment cancelled"}


def test_cancel_404_contract_shape(client):
    res = client.post("/api/cancel", json={"name": "Nobody"})
    assert res.status_code == 404
    assert res.json() == {"detail": "No active appointment found for this name"}


def test_check_contract_shape(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.get("/api/appointments/alice")
    assert res.status_code == 200
    body = res.json()
    assert set(body.keys()) == {"appointment"}
    assert set(body["appointment"].keys()) == {"name", "date", "time"}