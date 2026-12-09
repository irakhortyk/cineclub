# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial draft of the system description and requirements, I shared `docs/1-requirements/use-case-diagram.puml` and asked to review the PlantUML syntax, actor placement (primary vs. supporting), and naming conventions (verb + noun). |
| **What I accepted** | Accepted the suggestion to place the `Payment Service` actor with the `<<system>>` stereotype on the right side of the system boundary and verified the updated diagram by rendering the SVG on the PlantUML server. |
| **What I rejected, and why** | Rejected the suggestion to add `<<include>>` relationships for payment processing inside `Book Ticket`, because keeping the diagram simple without unnecessary `<<include>>` arrows avoids clutter and follows the lab guidelines. |

<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->

## Lab 2 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my own class diagram and ERD in `docs/2-structure/README.md`, I asked to verify the Mermaid diagram syntax, check association multiplicities, and ensure the crow's-foot notation matched the class diagram. |
| **What I accepted** | Accepted the confirmation that the many-to-many relationship between `Movie` and `Genre` requires the `movie_genres` join table with a composite primary key, and verified both diagrams by rendering them in GitHub Preview. |
| **What I rejected, and why** | Rejected the suggestion to introduce a separate `Seat` class with row and seat numbers, because tracking `capacity` and `seatsCount` keeps the domain model focused on core requirements without unnecessary complexity. |

## Lab 3 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After creating my own sequence diagram for `UC2 Book Ticket` and state machine for `Booking`, I shared `docs/3-behavior/README.md` to check the Mermaid syntax, verify that every synchronous request had a reply, and confirm that all states matched `BookingStatus` from Lab 2. |
| **What I accepted** | Accepted the syntax check confirming that the `alt` branches align with extensions `4a`, `4b`, and `6a`, and verified both rendered diagrams in GitHub Preview without errors. |
| **What I rejected, and why** | Rejected the suggestion to add an extra `PaymentFailed` state to the state diagram, as keeping the booking in `PendingPayment` until the 15-minute timeout expires matches the state enumeration defined in Lab 2. |

## Lab 4 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After drafting my C4 model in `workspace.dsl` and writing ADR-001, I asked to verify the Structurizr DSL syntax, check consistency with the actors in Lab 1 and participants in Lab 3, and review the structure of the decision record. |
| **What I accepted** | Accepted the verification that the `Web App`, `API`, and `Database` containers match the sequence diagram lifelines and that the external `Payment Service` is tagged as `External`, then rendered and exported `context.svg` and `containers.svg` in Structurizr Playground. |
| **What I rejected, and why** | Rejected adding a separate background worker container for expiring unpaid bookings, keeping expiration logic inside the `API` container to avoid unnecessary deployment complexity for a small system. |

## Lab 5 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Shared my implementation of `src/db.py`, `src/bookings.py`, and `src/api.py` to consult on SQLite foreign key constraints, debug JSON response formatting, and check consistency with Labs 1–4. |
| **What I accepted** | Accepted fixing `get_booking()` to map `snake_case` database columns to `camelCase` JSON keys and adding `PRAGMA foreign_keys = ON;` on connection, verified by running `unittest`. |
| **What I rejected, and why** | Rejected adding extra endpoints for `Cancel Booking` and `Check In Ticket`, keeping the code strictly focused on one vertical slice (`UC2 Book Ticket`). |
