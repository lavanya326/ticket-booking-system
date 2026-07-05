from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, ConfigDict

from .models import BookingStatus


# ---------- User ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    is_admin: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Movie ----------
class MovieCreate(BaseModel):
    title: str
    description: Optional[str] = None
    duration_minutes: int
    language: Optional[str] = None
    genre: Optional[str] = None


class MovieOut(MovieCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Theatre ----------
class TheatreCreate(BaseModel):
    name: str
    location: str


class TheatreOut(TheatreCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Show ----------
class ShowCreate(BaseModel):
    movie_id: int
    theatre_id: int
    show_time: datetime
    price: float
    total_seats: int = 40  # default -> 4 rows (A-D) x 10 seats


class ShowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    movie_id: int
    theatre_id: int
    show_time: datetime
    price: float
    total_seats: int


class ShowDetailOut(ShowOut):
    movie: MovieOut
    theatre: TheatreOut


class SeatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    seat_number: str
    is_booked: bool


# ---------- Booking ----------
class BookingCreate(BaseModel):
    show_id: int
    seat_numbers: List[str]  # e.g. ["A1", "A2"]


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    show_id: int
    booking_time: datetime
    total_amount: float
    status: BookingStatus
    seat_numbers: List[str] = []
