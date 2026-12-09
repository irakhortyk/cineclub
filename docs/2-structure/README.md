# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Viewer {
        name
        email
    }
    class Manager {
        name
        email
    }
    class Movie {
        title
        description
        durationMinutes
    }
    class Genre {
        name
    }
    class Screening {
        startsAt
        hallName
        capacity
        ticketPrice
        /availableSeats
    }
    class Booking {
        seatsCount
        createdAt
        status : BookingStatus
    }
    class BookingStatus {
        <<enumeration>>
        PendingPayment
        Paid
        Used
        Cancelled
        Expired
    }
    Manager "1" -- "0..*" Screening : schedules
    Movie "1" -- "0..*" Screening : is shown at
    Movie "0..*" -- "1..*" Genre : belongs to
    Viewer "1" -- "0..*" Booking : makes
    Screening "1" -- "0..*" Booking : receives
    Booking ..> BookingStatus
```

How to read it:

- A Manager schedules any number of Screenings; a screening has exactly one manager.
- A Movie is shown at any number of Screenings; a screening shows exactly one movie.
- A Movie belongs to one or more Genres; a genre groups any number of movies (many-to-many).
- A Viewer makes any number of Bookings over time; a booking belongs to exactly one viewer.
- A Screening receives any number of Bookings; a booking is for exactly one screening.
- `/availableSeats` is derived: the screening's `capacity` minus `seatsCount` of all active bookings (`PendingPayment`, `Paid`, or `Used`). It is computed, not stored.
- There is no composition in this model, on purpose: bookings must stay in history even if a screening is cancelled or archived.

A rule that the diagram cannot show: the total `seatsCount` of active bookings (`PendingPayment`, `Paid`, `Used`) for a screening cannot exceed its `capacity`.

## ERD

```mermaid
erDiagram
    managers ||--o{ screenings : schedules
    movies ||--o{ screenings : "is shown at"
    movies ||--|{ movie_genres : "belongs to"
    genres ||--o{ movie_genres : groups
    viewers ||--o{ bookings : makes
    screenings ||--o{ bookings : receives

    viewers {
        integer id PK
        text name
        text email UK
    }
    managers {
        integer id PK
        text name
        text email UK
    }
    movies {
        integer id PK
        text title
        text description
        integer duration_minutes
    }
    genres {
        integer id PK
        text name UK
    }
    movie_genres {
        integer movie_id PK, FK
        integer genre_id PK, FK
    }
    screenings {
        integer id PK
        integer movie_id FK
        integer manager_id FK
        text starts_at
        text hall_name
        integer capacity
        real ticket_price
    }
    bookings {
        integer id PK
        integer viewer_id FK
        integer screening_id FK
        integer seats_count
        text created_at
        text status
    }
    payment_events {
        integer id PK
        integer booking_id FK
        text event_type
        text created_at
        text processed_at
    }
```

`payment_events` holds asynchronous payment callbacks and refund events exchanged with the Payment Service. It is a technical table, so it is in the ERD and not in the class diagram.

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Viewer`, `Manager`, `Movie`, `Genre`, `Screening`, `Booking` | tables `viewers`, `managers`, `movies`, `genres`, `screenings`, `bookings` | a class becomes a table; its name is plural and lower-case |
| *(a domain class shows no identifier)* | `integer id PK` in every entity table | a table needs a primary key, so that other tables can point to a row |
| `Movie.durationMinutes`, `Screening.startsAt`, `Booking.seatsCount` | `movies.duration_minutes`, `screenings.starts_at`, `bookings.seats_count` | an attribute becomes a column; names are `camelCase` in the classes and `snake_case` in the database |
| `Viewer.email`, `Manager.email`, `Genre.name` | `UK` (unique key) | a value that must not repeat becomes a unique key |
| `Manager "1" -- "0..*" Screening` | `screenings.manager_id FK` | one-to-many: the foreign key is on the "many" side |
| `Movie "1" -- "0..*" Screening` | `screenings.movie_id FK` | one-to-many: the foreign key is on the "many" side |
| `Viewer "1" -- "0..*" Booking` | `bookings.viewer_id FK` | one-to-many: the foreign key is on the "many" side |
| `Screening "1" -- "0..*" Booking` | `bookings.screening_id FK` | one-to-many: the foreign key is on the "many" side |
| `Movie "0..*" -- "1..*" Genre` | table `movie_genres (movie_id, genre_id)` | many-to-many: a join table with a two-column primary key |
| `status : BookingStatus` | `bookings.status` (`text`) | an enumeration becomes a text column with a fixed list of values |
| `/availableSeats` | *(no column)* | derived: computed with a query, not stored |

**A rule the ERD cannot express — and where it will be enforced:**

- **Overbooking prevention (BR-1):** The total `seats_count` of active bookings (`PendingPayment`, `Paid`, `Used`) for a screening cannot exceed `screenings.capacity`. Enforced by the application code inside the booking transaction (`src/bookings.py`).
- **Positive capacity and seats count:** `screenings.capacity >= 1` and `bookings.seats_count >= 1`. Enforced by `CHECK` constraints in the database schema (`src/db.py`).
- **At least one genre per movie (`1..*`):** Foreign keys cannot enforce a minimum of one link. Enforced by the application code when creating a movie by inserting its `movie_genres` rows in the same transaction.
