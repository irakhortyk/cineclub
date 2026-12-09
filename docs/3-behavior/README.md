# Lab 3 — Behavior

## Sequence diagram: UC2 Book Ticket

```mermaid
sequenceDiagram
    actor Viewer
    participant Web as Web App
    participant API
    participant DB as Database
    participant Pay as Payment Service

    Note over Viewer, Web: upcoming screenings are displayed on the screen (steps 1–2)
    Viewer->>Web: bookTicket(screeningId, seatsCount)
    Web->>API: POST /bookings
    API->>DB: read screening details and sum of active booked seats
    DB-->>API: screening row and activeSeats

    alt screening has already started (4b)
        API-->>Web: 409 Conflict (screening already started)
        Web-->>Viewer: shows error message
    else fewer available seats than requested (4a)
        API-->>Web: 409 Conflict (not enough available seats)
        Web-->>Viewer: shows remaining seat count
    else booking is allowed
        API->>DB: insert booking (PendingPayment) and payment event
        DB-->>API: saved bookingId
        API->>Pay: createPaymentSession(bookingId, amount)
        alt Payment Service responds
            Pay-->>API: paymentUrl
            API-->>Web: 201 Created (booking, paymentUrl)
            Web-->>Viewer: shows booking and redirects to paymentUrl
        else Payment Service does not respond (6a)
            API->>DB: update booking status to Cancelled
            DB-->>API: updated
            API-->>Web: 503 Service Unavailable (try again later)
            Web-->>Viewer: shows error message
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–2: viewer chooses a screening, system shows details | not drawn; the note at the top says the list is already loaded via `GET /screenings` (`UC1 Browse Screenings`) |
| steps 3–4: viewer submits seats count, system checks time and availability | `bookTicket`, `POST /bookings`, and reading the screening and active bookings from `Database` |
| extension 4b: screening has already started | first branch of `alt`: `409 Conflict` returned to `Web App` and shown to `Viewer` |
| extension 4a: fewer available seats than requested | second branch of `alt`: `409 Conflict` with remaining seat count returned to `Viewer` |
| step 5: system creates booking (`PendingPayment`) and reserves seats | third branch of `alt`: `insert booking (PendingPayment)` in `Database` |
| step 6: system requests a payment link from Payment Service | synchronous call `createPaymentSession` to `Payment Service`, returning `paymentUrl` |
| extension 6a: Payment Service does not respond | nested `else` branch: `API` updates the booking to `Cancelled` to release the seats and returns `503 Service Unavailable` |
| step 7: system shows booking details and redirects to payment | `201 Created` returned by `API` and displayed to `Viewer` |

## State machine: Booking

```mermaid
stateDiagram-v2
    direction LR
    [*] --> PendingPayment : book
    PendingPayment --> Paid : paymentSucceeded
    PendingPayment --> Cancelled : cancel
    PendingPayment --> Expired : after(15 min)
    Paid --> Used : checkIn [screening started]
    Paid --> Cancelled : cancel [before screening] / refund
    Used --> [*]
    Cancelled --> [*]
    Expired --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | `paymentSucceeded` | `cancel` | `after(15 min)` | `checkIn` |
|---|---|---|---|---|
| **PendingPayment** | → Paid | → Cancelled | → Expired | reject |
| **Paid** | ignore | → Cancelled `[before screening]` `/ refund` *(F1)* | n/a | → Used `[screening started]` |
| **Used** | ignore | reject | n/a | reject |
| **Cancelled** | refund! *(F2)* | ignore | n/a | reject |
| **Expired** | refund! *(F2)* | reject | n/a | reject |

*`n/a`: the 15-minute payment timer runs only while the booking is in `PendingPayment`.*

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | `Paid` × `cancel` | The initial draft only allowed cancelling `PendingPayment` bookings, leaving viewers unable to cancel a paid ticket before the movie starts. | Allowed with a guard: `Paid` → `Cancelled` `[before screening]` `/ refund`, which triggers a refund event and frees the seats. |
| **F2** | `Cancelled` × `paymentSucceeded` and `Expired` × `paymentSucceeded` | A payment webhook from the external `Payment Service` can arrive a few seconds after the 15-minute timeout expires or right after the viewer cancels the booking. | The booking remains `Cancelled` or `Expired` (so the seat is not double-booked), and the system logs a `refund` event to return the money automatically. |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | `book`, `paymentSucceeded`, `checkIn` | `Used` | the main path |
| TC2 | `book`, `checkIn` | rejected (`PendingPayment` cannot be checked in) | a "reject" cell |
| TC3 | `book`, `paymentSucceeded`, `cancel` (before screening) | `Cancelled` (with refund) | finding F1 |
| TC4 | `book`, `after(15 min)`, `paymentSucceeded` | stays `Expired` (triggers automatic refund) | finding F2 |
