import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "cineclub.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS viewers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS managers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0)
);

CREATE TABLE IF NOT EXISTS genres (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INTEGER NOT NULL REFERENCES movies(id),
    genre_id INTEGER NOT NULL REFERENCES genres(id),
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE IF NOT EXISTS screenings (
    id INTEGER PRIMARY KEY,
    movie_id INTEGER NOT NULL REFERENCES movies(id),
    manager_id INTEGER NOT NULL REFERENCES managers(id),
    starts_at TEXT NOT NULL,
    hall_name TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity >= 1),
    ticket_price REAL NOT NULL CHECK (ticket_price >= 0)
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    viewer_id INTEGER NOT NULL REFERENCES viewers(id),
    screening_id INTEGER NOT NULL REFERENCES screenings(id),
    seats_count INTEGER NOT NULL CHECK (seats_count >= 1),
    created_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('PendingPayment', 'Paid', 'Used', 'Cancelled', 'Expired'))
);

CREATE TABLE IF NOT EXISTS payment_events (
    id INTEGER PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    event_type TEXT NOT NULL,
    created_at TEXT NOT NULL,
    processed_at TEXT
);
"""


def connect(db_path=DB_PATH):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO viewers (id, name, email) VALUES (1, 'Olena Koval', 'olena@example.com'), (2, 'Taras Melnyk', 'taras@example.com')"
        )
        conn.execute(
            "INSERT INTO managers (id, name, email) VALUES (1, 'Andrii Boyko', 'manager@cineclub.example.com')"
        )
        conn.execute(
            "INSERT INTO movies (id, title, description, duration_minutes) VALUES "
            "(1, 'Interstellar', 'A team of explorers travel through a wormhole in space.', 169), "
            "(2, 'Dune: Part Two', 'Paul Atreides unites with Chani and the Fremen.', 166)"
        )
        conn.execute("INSERT INTO genres (id, name) VALUES (1, 'Sci-Fi'), (2, 'Adventure')")
        conn.execute("INSERT INTO movie_genres (movie_id, genre_id) VALUES (1, 1), (1, 2), (2, 1)")
        conn.execute(
            "INSERT INTO screenings (id, movie_id, manager_id, starts_at, hall_name, capacity, ticket_price) VALUES "
            "(1, 1, 1, '2026-12-20T19:00:00+00:00', 'Main Hall', 5, 150.0), "
            "(2, 2, 1, '2026-12-01T18:00:00+00:00', 'Small Hall', 10, 120.0)"
        )
        conn.commit()
