from datetime import datetime, timezone
import pathlib
import sqlite3
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

import bookings
import db


class TestStateMachineAndBooking(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        db.init_db(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_every_allowed_transition(self):
        self.assertEqual(bookings.next_state("PendingPayment", "paymentSucceeded"), "Paid")
        self.assertEqual(bookings.next_state("PendingPayment", "cancel"), "Cancelled")
        self.assertEqual(bookings.next_state("PendingPayment", "expire"), "Expired")
        self.assertEqual(bookings.next_state("Paid", "checkIn"), "Used")
        self.assertEqual(bookings.next_state("Paid", "cancel"), "Cancelled")

    def test_every_other_state_event_pair_is_rejected(self):
        states = ["PendingPayment", "Paid", "Used", "Cancelled", "Expired"]
        events = ["paymentSucceeded", "cancel", "expire", "checkIn"]
        allowed = set(bookings.TRANSITIONS)
        for state in states:
            for event in events:
                if (state, event) not in allowed:
                    with self.assertRaises(bookings.NotAllowed, msg=f"{state} x {event}"):
                        bookings.next_state(state, event)

    def test_book_ticket_success(self):
        now = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
        result = bookings.book_ticket(self.conn, viewer_id=1, screening_id=1, seats_count=2, now=now)
        self.assertEqual(result["status"], "PendingPayment")
        self.assertEqual(result["seatsCount"], 2)
        self.assertIn("paymentUrl", result)
        self.assertEqual(bookings.available_seats(self.conn, 1), 3)

    def test_book_ticket_not_enough_seats_4a(self):
        now = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
        with self.assertRaises(bookings.NotAllowed):
            bookings.book_ticket(self.conn, viewer_id=1, screening_id=1, seats_count=10, now=now)

    def test_book_ticket_already_started_4b(self):
        now = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
        with self.assertRaises(bookings.NotAllowed):
            bookings.book_ticket(self.conn, viewer_id=1, screening_id=2, seats_count=1, now=now)


if __name__ == "__main__":
    unittest.main()
