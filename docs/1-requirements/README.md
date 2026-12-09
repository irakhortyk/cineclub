# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Viewer** | primary, a person | browses movies and books tickets for screenings |
| **Manager** | primary, a person | schedules screenings and validates tickets at the entrance |
| **Payment Service** | supporting, an external system | processes ticket payments and refunds |

## Use case specification: UC2 Book Ticket

| Field | Content |
|---|---|
| **Primary actor** | Viewer |
| **Level** | user goal |
| **Precondition** | The viewer is signed in. |
| **Success guarantee** | A booking with the status `PendingPayment` is stored for this viewer and screening, the requested seats are reserved, and a payment session is initiated. |

**Main success scenario**

1. Viewer chooses a screening from the list of upcoming screenings.
2. System shows the movie details, screening time, ticket price, and the number of available seats.
3. Viewer specifies the number of seats and submits the booking request.
4. System checks that the screening has not started yet and has enough available seats.
5. System creates a booking with the status `PendingPayment` and reserves the seats.
6. System requests a payment link from the Payment Service.
7. System shows the booking details and redirects the viewer to complete the payment.

**Extensions**

- **4a.** The screening has fewer available seats than requested:
  System refuses the booking and shows the remaining seat count. The use case continues at step 1.
- **4b.** The screening has already started:
  System refuses the booking and informs the viewer. The use case ends.
- **6a.** The Payment Service does not respond:
  System cancels the pending booking, releases the reserved seats, and informs the viewer to try again later. The use case ends.

**Words used above.** *Upcoming screening* — a scheduled screening whose start time has not passed yet. *Available seats* — the screening's total capacity minus seats in active bookings (`PendingPayment`, `Paid`, or `Used`).
