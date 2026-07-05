import string
from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_admin
from ..database import get_db

router = APIRouter(prefix="/shows", tags=["Shows"])

SEATS_PER_ROW = 10


def generate_seat_numbers(total_seats: int) -> List[str]:
    """Generates seat labels like A1..A10, B1..B10, etc."""
    seats = []
    row_idx = 0
    remaining = total_seats
    while remaining > 0:
        row_letter = string.ascii_uppercase[row_idx]
        count_this_row = min(SEATS_PER_ROW, remaining)
        for seat_num in range(1, count_this_row + 1):
            seats.append(f"{row_letter}{seat_num}")
        remaining -= count_this_row
        row_idx += 1
    return seats


@router.post("", response_model=schemas.ShowOut)
def create_show(
    show_in: schemas.ShowCreate,
    db: Session = Depends(get_db),
    _admin: models.User = Depends(get_current_admin),
):
    movie = db.query(models.Movie).filter(models.Movie.id == show_in.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    theatre = db.query(models.Theatre).filter(models.Theatre.id == show_in.theatre_id).first()
    if not theatre:
        raise HTTPException(status_code=404, detail="Theatre not found")

    show = models.Show(
        movie_id=show_in.movie_id,
        theatre_id=show_in.theatre_id,
        show_time=show_in.show_time,
        price=show_in.price,
        total_seats=show_in.total_seats,
    )
    db.add(show)
    db.flush()  # get show.id before commit

    for seat_number in generate_seat_numbers(show_in.total_seats):
        db.add(models.Seat(show_id=show.id, seat_number=seat_number))

    db.commit()
    db.refresh(show)
    return show


@router.get("", response_model=List[schemas.ShowDetailOut])
def list_shows(
    movie_id: Optional[int] = None,
    theatre_id: Optional[int] = None,
    show_date: Optional[date] = Query(None, description="Filter by date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    q = db.query(models.Show)
    if movie_id:
        q = q.filter(models.Show.movie_id == movie_id)
    if theatre_id:
        q = q.filter(models.Show.theatre_id == theatre_id)
    if show_date:
        start = datetime.combine(show_date, datetime.min.time())
        end = datetime.combine(show_date, datetime.max.time())
        q = q.filter(models.Show.show_time.between(start, end))
    return q.all()


@router.get("/{show_id}", response_model=schemas.ShowDetailOut)
def get_show(show_id: int, db: Session = Depends(get_db)):
    show = db.query(models.Show).filter(models.Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    return show


@router.get("/{show_id}/seats", response_model=List[schemas.SeatOut])
def get_seat_map(show_id: int, db: Session = Depends(get_db)):
    show = db.query(models.Show).filter(models.Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    return db.query(models.Seat).filter(models.Seat.show_id == show_id).all()
