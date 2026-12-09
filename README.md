# Name of Your System

_CineClub is a web system for booking tickets at a small campus cinema. Managers schedule movie screenings with a limited number of seats; viewers browse upcoming movies and book tickets online. Today, reservations are handled via messages and spreadsheets, which leads to double-booked seats and unpaid reservations blocking the hall. CineClub automates seat availability checks, payment confirmation, and automatic expiration of unpaid bookings._

| | |
|---|---|
| **Author** | _ Khortiuk Iryna, IPZ-33_ |
| **Roles** | _Viewer, Manager_ |
| **Main use case** | _UC2 Book Ticket_ |
| **Entity with a life cycle** | _Booking (PendingPayment $\rightarrow$ Paid, Used, Cancelled, Expired)_ |
| **External system** | _Payment Service_ |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it. Write two in Lab 1; add a row whenever
you find another one (a guard or a time event of your state machine in Lab 3 is a business rule too).

| # | Rule |
|---|---|
| BR-1 | _A screening has a fixed capacity (number of seats); a viewer cannot book a ticket if no free seats remain.._ |
| BR-2 | _An unpaid booking (PendingPayment) automatically expires after 15 minutes, releasing the seat for other viewers._ |

<!-- Everything marked TODO is yours to replace. When a lab is finished, no TODO is left on its page. -->
