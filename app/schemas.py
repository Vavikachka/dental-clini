from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# Схемы для пользователей
class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Схемы для врачей
class DoctorCreate(BaseModel):
    name: str
    specialty: str


class DoctorOut(BaseModel):
    id: int
    name: str
    specialty: str

    class Config:
        from_attributes = True


# Схемы для расписания
class ScheduleCreate(BaseModel):
    doctor_id: int
    slot_time: datetime


class ScheduleOut(BaseModel):
    id: int
    doctor_id: int
    slot_time: datetime
    is_booked: bool

    class Config:
        from_attributes = True


# Схемы для записей
class AppointmentOut(BaseModel):
    id: int
    user_id: int
    schedule_id: int
    created_at: datetime

    class Config:
        from_attributes = True