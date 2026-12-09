# Lab 5 — Build and check

## What was built

One vertical slice implementing the main use case **UC2 Book Ticket** from an HTTP API call down to a persistent SQLite database, together with the centralized `Booking` state machine and automated unit tests.

| File | What it is | Model it follows |
|---|---|---|
| `src/db.py` | Database container: creates the schema and seeds demo data | ERD and mapping table (Lab 2) |
| `src/bookings.py` | Business rules, `UC2 Book Ticket` logic, and the `TRANSITIONS` state machine table | Use case specification (Lab 1) & state machine (Lab 3) |
| `src/api.py` | API container: exposes `GET /screenings`, `POST /bookings`, and `GET /bookings/{id}` | Sequence diagram (Lab 3) & C4 container view (Lab 4) |
| `tests/test_bookings.py` | 5 automated unit tests covering state transitions and booking extensions | State-event table (Lab 3) & extensions `4a`, `4b` (Lab 1) |

## How to run it

Requires **Python 3.10 or newer** (standard library only; no external libraries to install). Commands below work on macOS, Linux, and Windows (Git Bash or Command Prompt; replace `python3` with `python` on Windows if needed).

```bash
python3 src/api.py
```

```bash
python3 -m unittest discover tests -v
```

**Example requests (run in a second terminal while the server is running):**

- **Main success scenario (`201 Created`):**
  ```bash
  curl -X POST [http://127.0.0.1:8000/bookings](http://127.0.0.1:8000/bookings) -H "Content-Type: application/json" -d "{\"viewerId\": 1, \"screeningId\": 1, \"seatsCount\": 2}"
  ```
  Returns `201 Created`:
  ```json
  {
    "id": 1,
    "viewerId": 1,
    "screeningId": 1,
    "seatsCount": 2,
    "createdAt": "2026-12-09T19:00:00+00:00",
    "status": "PendingPayment",
    "paymentUrl": "[https://pay.cineclub.example/session/1](https://pay.cineclub.example/session/1)"
  }
  ```

- **Refused request — not enough available seats, extension 4a (`409 Conflict`):**
  ```bash
  curl -X POST [http://127.0.0.1:8000/bookings](http://127.0.0.1:8000/bookings) -H "Content-Type: application/json" -d "{\"viewerId\": 2, \"screeningId\": 1, \"seatsCount\": 5}"
  ```
  Returns `409 Conflict`:
  ```json
  {
    "error": "Not enough available seats (remaining: 3)"
  }
  ```

## The state machine in the code

All state transitions of `Booking` are decided in `src/bookings.py` inside the dictionary `TRANSITIONS` and the function `next_state()`:

```python
TRANSITIONS = {
    ("PendingPayment", "paymentSucceeded"): "Paid",
    ("PendingPayment", "cancel"): "Cancelled",
    ("PendingPayment", "expire"): "Expired",
    ("Paid", "checkIn"): "Used",
    ("Paid", "cancel"): "Cancelled",  # Finding F1: allowed before screening with refund
}

def next_state(state, event):
    """The single place deciding whether an event is allowed in a given state."""
    if (state, event) not in TRANSITIONS:
        raise NotAllowed(f"Event '{event}' is not allowed when booking is '{state}'")
    return TRANSITIONS[(state, event)]
```

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Class `Booking`, table `bookings`, states `PendingPayment` … `Expired` (Lab 2) | `bookings` table in `src/db.py`, `CHECK` constraint, and `TRANSITIONS` in `src/bookings.py` use exact same names | **convergence** | — |
| 2 | Class diagram attributes use `camelCase` (`seatsCount`, `createdAt`), ERD uses `snake_case` (`seats_count`, `created_at`) | Initial draft returned `snake_case` DB column names in JSON responses | **divergence** | **Fixed the code:** `get_booking()` maps database columns to `camelCase` JSON fields (`seatsCount`, `createdAt`), keeping `snake_case` inside SQLite. |
| 3 | UC2 extensions `4a` (not enough seats) and `4b` (screening started) (Lab 1) | `book_ticket()` in `src/bookings.py` checks both rules and raises `NotAllowed`, which `src/api.py` maps to `409 Conflict` | **convergence** | — |
| 4 | State machine trigger `after(15 min)` (Lab 3) | Event is named `"expire"` in `TRANSITIONS`, and no background scheduler runs automatically yet | **divergence** (name), **absence** (timer) | **Accept for MVP:** `after(15 min)` is UML notation for a timeout event; automated background scheduling will be added in the next iteration. |
| 5 | Container `Web App` in C4 container view (Lab 4) | Not built; requests are sent via `curl` and unit tests | **absence** | **Accept for MVP:** vertical slice focuses on API + database first before building the browser UI. |
| 6 | Relationship `API -> Payment Service` (`HTTPS/JSON`) (Lab 4) | Simulated by writing a `'session_created'` record to `payment_events` and returning a placeholder `paymentUrl` | **absence** | **Accept for MVP:** avoids external network dependencies during local testing while preserving the database audit trail. |
| 7 | UC2 precondition: "The viewer is signed in" (Lab 1) | No authentication middleware; `viewerId` is passed directly in the `POST /bookings` JSON body | **absence** | **Accept for MVP only:** acceptable for demonstrating the booking slice locally, but real authentication must be added before deployment. |

**What the comparison showed.** The models and the code agree on all domain entity names, database schema constraints, booking lifecycle states, and core validation rules (`4a` and `4b`). One naming inconsistency in API JSON field formatting was fixed in the code (row 2), while four model elements—the browser `Web App`, live `Payment Service` HTTP calls, automated timeout scheduling, and user authentication—remain intentional MVP absences documented above.
