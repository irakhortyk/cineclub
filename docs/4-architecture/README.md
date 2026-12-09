# Lab 4 — Architecture

The model is one text file: [workspace.dsl](workspace.dsl) (Structurizr DSL). Both pictures below are **views of that
one model**, exported from it.

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | User interface for viewers to browse screenings and book tickets, and for managers to schedule screenings and check in tickets; holds no business rules. |
| **API** | Python | Enforces all business rules (seat availability checks, overbooking prevention, booking state transitions) and exposes the REST API. |
| **Database** | SQLite | Stores persistent data: viewers, managers, movies, genres, screenings, bookings, and payment events. |

## ADR-001 — Reserve seats temporarily in `PendingPayment` before redirecting to the Payment Service

**Status:** accepted

**Context.** When a viewer books tickets (`UC2 Book Ticket`, steps 5–6), the system redirects them to the external `Payment Service` to complete payment. Online payment takes time, and multiple viewers may try to book the last remaining seats for a popular screening simultaneously. Without a temporary reservation, two viewers could pay for the same seat; conversely, holding seats indefinitely for abandoned checkouts would block hall capacity (BR-1, BR-2).

**Decision.** The API creates a `Booking` record with the status `PendingPayment` inside a database transaction (immediately counting those seats against available capacity) and requests a payment session from the `Payment Service`. If the `Payment Service` is unreachable (extension `6a`), the API immediately marks the booking as `Cancelled`. Otherwise, the viewer has 15 minutes to complete payment before a timeout transitions the booking to `Expired` and releases the seats.

**Consequences.**

- ✓ Prevents double-booking while a viewer is entering card details on the external payment page.
- ✓ Keeps the system outside PCI DSS compliance scope because card data is handled solely by the `Payment Service`.
- ✗ Requires a scheduled expiration check (`after(15 min)`) to release seats from abandoned `PendingPayment` bookings.
- ✗ Introduces a race condition when a late payment webhook arrives just after expiration, which must be handled by issuing an automatic refund (Finding F2 in Lab 3).

**Alternatives that were rejected.** Creating the booking only after receiving payment confirmation would simplify the state machine by removing `PendingPayment` and `Expired`, but if two viewers pay simultaneously for the last seat, the second viewer's payment succeeds for an already sold-out screening. Processing card payments directly inside the API would avoid external redirects, but requires storing or handling sensitive card details and adds heavy security compliance overhead.
