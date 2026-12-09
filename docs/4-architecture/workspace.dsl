workspace "CineClub" "Ticket booking system for a small campus cinema: browse screenings, book tickets, check in." {

    model {
        viewer = person "Viewer" "Browses upcoming movies and books tickets for screenings"
        manager = person "Manager" "Schedules screenings and validates tickets at the entrance"

        cineClub = softwareSystem "CineClub" "Screenings, seat reservations, and ticket validation for a campus cinema" {
            webApp = container "Web App" "User interface for viewers and managers" "HTML, JavaScript" "Browser"
            api = container "API" "Business rules, booking lifecycle, and REST API" "Python"
            database = container "Database" "Movies, genres, screenings, bookings, and payment events" "SQLite" "Database"
        }

        paymentService = softwareSystem "Payment Service" "Processes online ticket payments and refunds" "External"

        viewer -> webApp "Browses screenings and books tickets with"
        manager -> webApp "Schedules screenings and checks in tickets with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> paymentService "Creates payment sessions and requests refunds via" "HTTPS/JSON"
    }

    views {
        systemContext cineClub "context" {
            include *
            autolayout tb
        }

        container cineClub "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #999999
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Browser" {
                shape WebBrowser
            }
            element "Database" {
                shape Cylinder
            }
        }
    }

}
