from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import re
from db import connect, init_db
from bookings import NotAllowed, NotFound, book_ticket, get_booking


class CineClubHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        conn = connect()
        try:
            if self.path == "/screenings":
                rows = conn.execute(
                    "SELECT s.id, m.title, s.starts_at, s.hall_name, s.capacity, s.ticket_price "
                    "FROM screenings s JOIN movies m ON m.id = s.movie_id"
                ).fetchall()
                data = [dict(r) for r in rows]
                self._send_json(200, data)
            elif match := re.fullmatch(r"/bookings/(\d+)", self.path):
                booking = get_booking(conn, int(match.group(1)))
                self._send_json(200, booking)
            else:
                self._send_json(404, {"error": "Endpoint not found"})
        except NotFound as exc:
            self._send_json(404, {"error": str(exc)})
        finally:
            conn.close()

    def do_POST(self):
        if self.path != "/bookings":
            self._send_json(404, {"error": "Endpoint not found"})
            return

        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or "{}")
            viewer_id = payload["viewerId"]
            screening_id = payload["screeningId"]
            seats_count = payload["seatsCount"]
        except (json.JSONDecodeError, KeyError):
            self._send_json(400, {"error": "viewerId, screeningId, and seatsCount are required"})
            return

        conn = connect()
        try:
            booking = book_ticket(conn, viewer_id, screening_id, seats_count)
            self._send_json(201, booking)
        except NotFound as exc:
            self._send_json(404, {"error": str(exc)})
        except NotAllowed as exc:
            self._send_json(409, {"error": str(exc)})
        finally:
            conn.close()


def run(port=8000):
    conn = connect()
    init_db(conn)
    conn.close()
    server = HTTPServer(("127.0.0.1", port), CineClubHandler)
    print(f"CineClub API running on http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
