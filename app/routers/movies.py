from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_admin
from ..database import get_db

router = APIRouter(tags=["Movies & Theatres"])


# ---------- Movies ----------
@router.post("/movies", response_model=schemas.MovieOut)
def create_movie(
    movie_in: schemas.MovieCreate,
    db: Session = Depends(get_db),
    _admin: models.User = Depends(get_current_admin),
):
    movie = models.Movie(**movie_in.model_dump())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


@router.get("/movies", response_model=List[schemas.MovieOut])
def list_movies(db: Session = Depends(get_db)):
    return db.query(models.Movie).all()


@router.get("/movies/{movie_id}", response_model=schemas.MovieOut)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.delete("/movies/{movie_id}", status_code=204)
def delete_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    _admin: models.User = Depends(get_current_admin),
):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    db.delete(movie)
    db.commit()


# ---------- Theatres ----------
@router.post("/theatres", response_model=schemas.TheatreOut)
def create_theatre(
    theatre_in: schemas.TheatreCreate,
    db: Session = Depends(get_db),
    _admin: models.User = Depends(get_current_admin),
):
    theatre = models.Theatre(**theatre_in.model_dump())
    db.add(theatre)
    db.commit()
    db.refresh(theatre)
    return theatre


@router.get("/theatres", response_model=List[schemas.TheatreOut])
def list_theatres(db: Session = Depends(get_db)):
    return db.query(models.Theatre).all()
