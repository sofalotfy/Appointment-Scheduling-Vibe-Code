from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import db, services
from app.models import BookRequest, CancelRequest, RescheduleRequest

TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "index.html"


@asynccontextmanager
async def lifespan(_app):
    db.init_db()
    yield


app = FastAPI(title="Appointment Scheduler", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


def get_conn():
    conn = db.connect()
    try:
        yield conn
    finally:
        conn.close()


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(TEMPLATE_PATH.read_text())


@app.get("/api/days")
def list_days(conn=Depends(get_conn)):
    return {"days": services.list_available_days(conn)}


@app.get("/api/days/{date}/slots")
def slots_for_day(date: str, conn=Depends(get_conn)):
    try:
        slots = services.available_slots(conn, date)
    except services.ValidationError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return {"date": date, "slots": slots}


@app.post("/api/book", status_code=201)
def book(req: BookRequest, conn=Depends(get_conn)):
    try:
        appointment = services.book(conn, req.name, req.date, req.time)
    except services.RescheduleConfirmationRequired as exc:
        return JSONResponse(
            status_code=409,
            content={
                "detail": str(exc),
                "reschedule_required": True,
                "existing": exc.existing,
            },
        )
    except services.SlotTakenError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except services.ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return {"message": "Appointment booked", "appointment": appointment}


@app.post("/api/reschedule")
def reschedule(req: RescheduleRequest, conn=Depends(get_conn)):
    try:
        appointment = services.reschedule(conn, req.name, req.date, req.time)
    except services.NoAppointmentError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except services.SlotTakenError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except services.ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return {"message": "Appointment rescheduled", "appointment": appointment}


@app.post("/api/cancel")
def cancel(req: CancelRequest, conn=Depends(get_conn)):
    try:
        return services.cancel(conn, req.name)
    except services.NoAppointmentError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/api/appointments/{name}")
def get_appointment(name: str, conn=Depends(get_conn)):
    try:
        return {"appointment": services.check(conn, name)}
    except services.NoAppointmentError as exc:
        raise HTTPException(status_code=404, detail=str(exc))