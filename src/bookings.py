from datetime import datetime, timezone


class NotAllowed(Exception):
    pass


class NotFound(Exception):
    pass


TRANSITIONS = {
    ("PendingPayment", "paymentSucceeded"): "Paid",
    ("PendingPayment", "cancel"): "Cancelled",
    ("PendingPayment", "expire"): "Expired",
    ("Paid", "checkIn"): "Used",
    ("Paid", "cancel"): "Cancelled",  
}


def next_state(state, event):
    """The single place deciding whether an event is allowed in a given state."""
    if (state, event) not in TRANSITIONS:
        raise NotAllowed(f"Event '{event}' is not allowed when booking is '{state}'")
    return TRANSITIONS[(state, event)]


def available_seats(conn, screening_id):
    row = conn.execute("SELECT capacity FROM screenings WHERE id = ?", (screening_id,)).fetchone()
    if row is None:
        raise NotFound("Screening not found")
    booked = conn.execute(
        "SELECT COALESCE(SUM(seats_count), 0) AS total FROM bookings "
        "WHERE screening_id = ? AND status IN ('PendingPayment', 'Paid', 'Used')",
        (screening_id,),
    ).fetchone()["total"]
    return row["capacity"] - booked


def get_booking(conn, booking_id):
    row = conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if row is None:
        raise NotFound("Booking not found")
    return {
        "id": row["id"],
        "viewerId": row["viewer_id"],
        "screeningId": row["screening_id"],
        "seatsCount": row["seats_count"],
        "createdAt": row["created_at"],
        "status": row["status"],
    }


def book_ticket(conn, viewer_id, screening_id, seats_count, now=None):
    """UC2 Book Ticket: steps 4 to 7 of the main success scenario."""
    now = now or datetime.now(timezone.utc)
    if not isinstance(seats_count, int) or seats_count < 1:
        raise NotAllowed("seatsCount must be at least 1")

    with conn:
        viewer = conn.execute("SELECT id FROM viewers WHERE id = ?", (viewer_id,)).fetchone()
        screening = conn.execute("SELECT * FROM screenings WHERE id = ?", (screening_id,)).fetchone()
        if viewer is None or screening is None:
            raise NotFound("Viewer or screening not found")

        starts_at = datetime.fromisoformat(screening["starts_at"])
        if starts_at <= now:
            raise NotAllowed("Screening has already started")

        free = available_seats(conn, screening_id)
        if free < seats_count:
            raise NotAllowed(f"Not enough available seats (remaining: {free})")

        cursor = conn.execute(
            "INSERT INTO bookings (viewer_id, screening_id, seats_count, created_at, status) "
            "VALUES (?, ?, ?, ?, 'PendingPayment')",
            (viewer_id, screening_id, seats_count, now.isoformat()),
        )
        booking_id = cursor.lastrowid

        conn.execute(
            "INSERT INTO payment_events (booking_id, event_type, created_at) VALUES (?, 'session_created', ?)",
            (booking_id, now.isoformat()),
        )

    booking = get_booking(conn, booking_id)
    booking["paymentUrl"] = f"https://pay.cineclub.example/session/{booking_id}"
    return booking
