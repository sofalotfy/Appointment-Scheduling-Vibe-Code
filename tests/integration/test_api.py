from datetime import date, timedelta

DAY = (date.today() + timedelta(days=1)).isoformat()
DAY2 = (date.today() + timedelta(days=2)).isoformat()
OUTSIDE = (date.today() + timedelta(days=15)).isoformat()


def test_list_days_returns_next_14_days(client):
    res = client.get("/api/days")
    assert res.status_code == 200
    body = res.json()
    assert len(body["days"]) == 14
    assert body["days"][0]["date"] == DAY
    assert body["days"][0]["available_slots"] == 8


def test_list_slots_for_day(client):
    res = client.get(f"/api/days/{DAY}/slots")
    assert res.status_code == 200
    assert res.json()["slots"] == [
        "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00",
    ]


def test_slots_out_of_window_returns_404(client):
    res = client.get(f"/api/days/{OUTSIDE}/slots")
    assert res.status_code == 404


def test_book_new_appointment_returns_201(client):
    res = client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    assert res.status_code == 201
    body = res.json()
    assert body["message"] == "Appointment booked"
    assert body["appointment"] == {"name": "alice", "date": DAY, "time": "09:00"}


def test_book_existing_name_returns_confirmation_without_change(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "10:00"})
    assert res.status_code == 409
    body = res.json()
    assert body["reschedule_required"] is True
    assert body["existing"] == {"name": "alice", "date": DAY, "time": "09:00"}
    check = client.get("/api/appointments/alice")
    assert check.json()["appointment"]["time"] == "09:00"


def test_book_taken_slot_returns_409(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post("/api/book", json={"name": "Bob", "date": DAY, "time": "09:00"})
    assert res.status_code == 409
    assert res.json()["detail"] == "That time slot is already taken"


def test_reschedule_after_confirmation(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post(
        "/api/reschedule", json={"name": "Alice", "date": DAY2, "time": "10:00"}
    )
    assert res.status_code == 200
    assert res.json()["message"] == "Appointment rescheduled"
    assert res.json()["appointment"] == {"name": "alice", "date": DAY2, "time": "10:00"}


def test_reschedule_unknown_name_returns_404(client):
    res = client.post(
        "/api/reschedule", json={"name": "Alice", "date": DAY, "time": "09:00"}
    )
    assert res.status_code == 404


def test_reschedule_cannot_overwrite_another_user(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    client.post("/api/book", json={"name": "Bob", "date": DAY, "time": "10:00"})
    res = client.post(
        "/api/reschedule", json={"name": "Alice", "date": DAY, "time": "10:00"}
    )
    assert res.status_code == 409
    assert res.json()["detail"] == "That time slot is already taken"


def test_cancel_removes_appointment(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.post("/api/cancel", json={"name": "Alice"})
    assert res.status_code == 200
    assert res.json()["message"] == "Appointment cancelled"
    assert client.get("/api/appointments/alice").status_code == 404


def test_cancel_unknown_name_returns_404(client):
    res = client.post("/api/cancel", json={"name": "Alice"})
    assert res.status_code == 404


def test_check_returns_appointment(client):
    client.post("/api/book", json={"name": "Alice", "date": DAY, "time": "09:00"})
    res = client.get("/api/appointments/Alice")
    assert res.status_code == 200
    assert res.json()["appointment"] == {"name": "alice", "date": DAY, "time": "09:00"}


def test_check_unknown_name_returns_404(client):
    assert client.get("/api/appointments/alice").status_code == 404


def test_validation_errors_are_422(client):
    assert (
        client.post(
            "/api/book", json={"name": "   ", "date": DAY, "time": "09:00"}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/book", json={"name": "Alice", "date": "not-a-date", "time": "09:00"}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/book", json={"name": "Alice", "date": DAY, "time": "25:00"}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/book", json={"name": "Alice", "date": OUTSIDE, "time": "09:00"}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/book", json={"name": "Alice", "date": DAY, "time": "18:00"}
        ).status_code
        == 422
    )