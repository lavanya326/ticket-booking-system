from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def _booking_to_out(booking: models.Booking) -> schemas.BookingOut:
    return schemas.BookingOut(
        id=booking.id,
        show_id=booking.show_id,
        booking_time=booking.booking_time,
        total_amount=booking.total_amount,
        status=booking.status,
        seat_numbers=[bs.seat.seat_number for bs in booking.seats],
    )


@router.post("", response_model=schemas.BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_in: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    show = db.query(models.Show).filter(models.Show.id == booking_in.show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    if not booking_in.seat_numbers:
        raise HTTPException(status_code=400, detail="At least one seat must be selected")

    # Fetch requested seats for this show
    seats = (
        db.query(models.Seat)
        .filter(
            models.Seat.show_id == show.id,
            models.Seat.seat_number.in_(booking_in.seat_numbers),
        )
        .all()
    )

    found_numbers = {s.seat_number for s in seats}
    missing = set(booking_in.seat_numbers) - found_numbers
    if missing:
        raise HTTPException(status_code=404, detail=f"Seats not found: {sorted(missing)}")

    already_booked = [s.seat_number for s in seats if s.is_booked]
    if already_booked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Seats already booked: {sorted(already_booked)}",
        )

    total_amount = show.price * len(seats)

    booking = models.Booking(
        user_id=current_user.id,
        show_id=show.id,
        total_amount=total_amount,
        status=models.BookingStatus.CONFIRMED,
    )
    db.add(booking)
    db.flush()  # get booking.id

    for seat in seats:
        seat.is_booked = True
        db.add(models.BookingSeat(booking_id=booking.id, seat_id=seat.id))

    try:
        db.commit()
    except IntegrityError:
        # Another request booked one of these seats concurrently.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="One or more selected seats were just booked by someone else. Please retry.",
        )

    db.refresh(booking)
    return _booking_to_out(booking)


@router.get("/me", response_model=List[schemas.BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    bookings = (
        db.query(models.Booking).filter(models.Booking.user_id == current_user.id).all()
    )
    return [_booking_to_out(b) for b in bookings]


@router.post("/{booking_id}/cancel", response_model=schemas.BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your booking")
    if booking.status == models.BookingStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Booking already cancelled")

    booking.status = models.BookingStatus.CANCELLED
    for bs in booking.seats:
        bs.seat.is_booked = False

    db.commit()
    db.refresh(booking)
    return _booking_to_out(booking)
