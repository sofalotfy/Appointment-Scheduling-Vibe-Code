from datetime import date, time

from pydantic import BaseModel, field_validator


class AppointmentRequest(BaseModel):
    name: str
    date: str
    time: str

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value):
        if not value.strip():
            raise ValueError("name must not be empty")
        return value.strip()

    @field_validator("date")
    @classmethod
    def date_is_valid(cls, value):
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("date must be formatted as YYYY-MM-DD") from exc
        return value

    @field_validator("time")
    @classmethod
    def time_is_valid(cls, value):
        try:
            time.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("time must be formatted as HH:MM") from exc
        return value


class BookRequest(AppointmentRequest):
    pass


class RescheduleRequest(AppointmentRequest):
    pass


class CancelRequest(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value):
        if not value.strip():
            raise ValueError("name must not be empty")
        return value.strip()


class AppointmentResponse(BaseModel):
    name: str
    date: str
    time: str