# Ticket Booking System (FastAPI + SQLite)

A movie ticket booking API: users, movies, theatres, shows, seat maps, and
race-condition-safe seat booking.

## Setup

```bash
cd ticket_booking_system
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs (Swagger UI): http://127.0.0.1:8000/docs

SQLite file `ticket_booking.db` is created automatically on first run.

## Making yourself an admin

Movie/theatre/show creation requires `is_admin = True`. There's no admin
signup endpoint on purpose (keeps it out of reach of the public API) —
after registering, flip the flag directly in the DB:

```bash
sqlite3 ticket_booking.db "UPDATE users SET is_admin = 1 WHERE email = 'you@example.com';"
```

## Frontend

A single-file vanilla HTML/CSS/JS UI lives at `frontend/index.html` — no
build step, no framework. It covers the full flow: register/login, browse
movies → showtimes → seat map, select and book seats, view/cancel bookings.

To use it:

1. Start the backend (`uvicorn app.main:app --reload`) — CORS is already
   enabled for local dev.
2. Just open `frontend/index.html` directly in a browser (double-click it,
   or `open frontend/index.html` / `start frontend/index.html`).
3. If your API isn't at `http://127.0.0.1:8000`, edit the "API base" field
   at the bottom of the page.

Note: the auth token and selected seats are kept in memory only (by design),
so refreshing the page logs you out — that's expected for this simple build,
not a bug.

## Typical flow

1. `POST /auth/register` — create a user
2. `POST /auth/login` — form-encoded `username` (your email) + `password` → returns JWT
3. Use the token as `Authorization: Bearer <token>` for everything else
4. (as admin) `POST /movies`, `POST /theatres`, `POST /shows` — shows auto-generate
   a seat map (`A1, A2, ... B1, B2, ...`) based on `total_seats`
5. `GET /shows?movie_id=1&show_date=2026-07-10` — browse shows
6. `GET /shows/{show_id}/seats` — see which seats are free
7. `POST /bookings` with `{"show_id": 1, "seat_numbers": ["A1", "A2"]}` — book seats
8. `GET /bookings/me` — booking history
9. `POST /bookings/{booking_id}/cancel` — cancel and free up the seats

## Design notes

- **Double-booking protection**: seats are checked and marked `is_booked`
  inside one transaction; a DB-level `UNIQUE` constraint on
  `booking_seats.seat_id` catches any race the application check misses,
  returning `409 Conflict` so the client can retry with a fresh seat map.
- **Auth**: JWT (`python-jose`) + bcrypt password hashing (`passlib`).
- **Why SQLite is fine here**: it's a single-writer database — writes are
  serialized automatically, which is what keeps the seat-locking logic
  simple. For a multi-instance production deployment, swap in Postgres
  and use `SELECT ... FOR UPDATE` on the seat rows instead.

## Project structure

```
app/
├── main.py            # FastAPI app, router registration, CORS
├── database.py         # engine/session setup
├── models.py           # SQLAlchemy models
├── schemas.py           # Pydantic request/response models
├── auth.py             # password hashing, JWT, dependency guards
└── routers/
    ├── auth.py          # register/login
    ├── movies.py        # movies + theatres CRUD
    ├── shows.py         # shows + seat map + seat generation
    └── bookings.py       # booking creation, history, cancellation

frontend/
└── index.html          # standalone vanilla HTML/CSS/JS UI
```

## Next steps you could add

- Payment integration (mock or real gateway)
- Seat hold/reservation with expiry (e.g. 5-minute lock before payment)
- Email/SMS confirmation
- Alembic migrations instead of `create_all`
- Rate limiting on booking endpoint
