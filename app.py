"""
TATTVAM — Beyond Travel, Into Tradition
Full-stack Python backend using only the Python standard library (http.server + sqlite3).

Run:
    python app.py
Then open:
    http://localhost:8000
"""

from __future__ import annotations

import datetime as dt
import json
import mimetypes
import os
import re
import sqlite3
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "tattvam.db"

# Centralized site configuration (update contact details & founder info here)
SITE_CONFIG: dict[str, Any] = {
    "brandName": "TATTVAM",
    "tagline": "Beyond Travel, Into Tradition",
    "baseCity": "Indore, Madhya Pradesh",
    "servingCities": ["Ujjain", "Omkareshwar", "Sehore", "Nalkheda"],
    "phoneDisplay": "+91 98260 00000",
    "whatsappNumber": "919826000000",  # Digits only with country code
    "email": "namaste@tattvamjourneys.in",
    "hours": "Daily: 6:30 AM – 10:00 PM IST",
    "founder": {
        "name": "Gouransh Ujjainiya",
        "role": "Founder & Sacred Hospitality Curator",
        "quote": (
            "A pilgrimage should never feel rushed or transactional. When travel, stay, "
            "and darshan unfold with quiet grace, every devotee returns home with peace."
        ),
        "bio": (
            "Rooted in the cultural heart of Malwa, Tattvam was envisioned to elevate spiritual "
            "travel across Madhya Pradesh's most revered shrines. Combining thoughtful local "
            "coordination, warm heritage hospitality, and chauffeur-driven comfort, we handle "
            "every detail so families and devotees remain immersed in devotion."
        ),
        "highlights": [
            {"value": "4+", "label": "Sacred Shrines"},
            {"value": "100%", "label": "Private AC Fleet"},
            {"value": "24×7", "label": "On-Trip Concierge"},
        ],
    },
}

ALLOWED_STATUSES = ("New", "Quoted", "Confirmed", "Completed")
DB_LOCK = threading.Lock()

# Seed data mirroring the exact packages and inclusions from the Tattvam design
SEED_PACKAGES: list[dict[str, Any]] = [
    {
        "slug": "kubereshwar-baglamukhi",
        "title": "Kubereshwar Dham & Maa Baglamukhi",
        "category": "shakti-dham",
        "category_label": "Shakti & Dham",
        "duration_badge": "1N / 2D Flexible",
        "eyebrow": "SHAKTI & DHAM • 1N / 2D FLEXIBLE",
        "image": "/images/pkg-kubereshwar.svg",
        "summary": (
            "A deeply revered pilgrimage uniting the divine grace of Kubereshwar Dham in "
            "Sehore with the sacred power of Maa Baglamukhi Siddha Peeth in Nalkheda."
        ),
        "description": (
            "Experience a calm, well-paced spiritual retreat connecting two celebrated centers "
            "of faith near Indore. From dedicated pickup and restful heritage accommodation to "
            "guided puja coordination, every step is arranged with reverence and comfort."
        ),
        "highlights": [
            "Kubereshwar Dham, Sehore",
            "Maa Baglamukhi Siddha Peeth, Nalkheda",
            "Guided Puja & Darshan Coordination",
            "Comfortable Chauffeur-Driven AC Cab",
            "Dedicated Pickup & Drop from Indore",
        ],
        "inclusions": [
            "Comfortable Stay",
            "Private Cab & Driver",
            "Railway/Hotel Pickup",
            "Guided Darshan Support",
        ],
        "sort_order": 1,
    },
    {
        "slug": "ujjain-spiritual-darshan",
        "title": "Ujjain Spiritual Darshan",
        "category": "jyotirlinga",
        "category_label": "Jyotirlinga Special",
        "duration_badge": "1 Day / 1N–2D",
        "eyebrow": "JYOTIRLINGA SPECIAL • 1 DAY / 1N-2D OPTION",
        "image": "/images/pkg-ujjain.svg",
        "summary": (
            "Immerse yourself in the timeless sanctity of Avantika with curated darshan at "
            "Shri Mahakaleshwar Jyotirlinga, Mahakaal Lok, and sacred Shakti Peeth temples."
        ),
        "description": (
            "Journey into the spiritual capital of Malwa at an unhurried pace. Whether visiting "
            "for a single blessed day or an overnight stay with evening Aarti, our local hosts "
            "manage timings, private transfers, and darshan logistics effortlessly."
        ),
        "highlights": [
            "Shri Mahakaleshwar Jyotirlinga Darshan",
            "Shri Mahakaal Lok Corridor Evening Walk",
            "Kaal Bhairav Temple",
            "Harsiddhi Mata Mandir (Shakti Peeth)",
            "Ram Ghat (Optional Sandhya Aarti)",
        ],
        "inclusions": [
            "Comfortable Stay",
            "Private Cab & Driver",
            "Railway/Hotel Pickup",
            "Guided Darshan Support",
        ],
        "sort_order": 2,
    },
    {
        "slug": "omkareshwar-narmada-yatra",
        "title": "Omkareshwar & Narmada Yatra",
        "category": "jyotirlinga",
        "category_label": "Jyotirlinga & River",
        "duration_badge": "1 Day / 1N–2D",
        "eyebrow": "JYOTIRLINGA & RIVER • 1 DAY / 1N-2D OPTION",
        "image": "/images/pkg-omkareshwar.svg",
        "summary": (
            "Cross the tranquil waters of the holy Narmada to Mandhata Island for sacred "
            "Jyotirlinga darshan, serene boat rides, and contemplative riverside calm."
        ),
        "description": (
            "Surrounded by gentle hills and sacred river breezes, Omkareshwar offers rare "
            "spiritual stillness. Enjoy seamlessly arranged island darshan, Mamleshwar Temple "
            "visits, the Statue of Oneness, and peaceful evening moments by the ghat in calm."
        ),
        "highlights": [
            "Omkareshwar Jyotirlinga Temple",
            "Mamleshwar Temple (Amareshwar)",
            "Holy Narmada Ghat & Boat Ride",
            "Statue of Oneness (Adi Shankaracharya)",
            "Local Heritage Walk",
        ],
        "inclusions": [
            "Comfortable Stay",
            "Private Cab & Driver",
            "Railway/Hotel Pickup",
            "Guided Darshan Support",
        ],
        "sort_order": 3,
    },
    {
        "slug": "complete-4-stop-sacred-circuit",
        "title": "Complete 2N/3D 4-Stop Sacred Circuit",
        "category": "complete-circuit",
        "category_label": "Complete Circuit",
        "duration_badge": "2N / 3D",
        "eyebrow": "COMPLETE CIRCUIT • 2 NIGHTS / 3 DAYS",
        "image": "/images/pkg-circuit.svg",
        "summary": (
            "Our signature all-encompassing yatra uniting Ujjain, Omkareshwar, Sehore, and "
            "Nalkheda with seamless end-to-end stay, cab, pickup, and hospitality management."
        ),
        "description": (
            "Designed for devotees and families seeking the complete spiritual arc of Madhya "
            "Pradesh in a single, thoughtfully paced itinerary. Travel in comfort across all "
            "four revered shrines with unified concierge coordination and hospitality management."
        ),
        "highlights": [
            "Ujjain: Mahakaleshwar & Mahakaal Lok",
            "Omkareshwar: Jyotirlinga & Narmada Ghat",
            "Sehore: Kubereshwar Dham",
            "Nalkheda: Maa Baglamukhi Mandir",
            "Complete Stay, Cab, Pickup & Management",
        ],
        "inclusions": [
            "Comfortable Stay",
            "Private Cab & Driver",
            "Railway/Hotel Pickup",
            "Guided Darshan Support",
        ],
        "sort_order": 4,
    },
]

SEED_SERVICES: list[dict[str, Any]] = [
    {
        "slug": "private-ac-fleet",
        "icon": "car",
        "title": "Private Chauffeur-Driven AC Cabs",
        "description": (
            "Clean, spacious sedans, SUVs, and Tempo Travellers with courteous local drivers "
            "experienced in temple routes and early-morning darshan schedules."
        ),
        "sort_order": 1,
    },
    {
        "slug": "curated-stays",
        "icon": "bed",
        "title": "Comfortable Boutique Stays",
        "description": (
            "Handpicked serene hotels and family-friendly retreats located conveniently close "
            "to major temples with quiet rooms and warm hospitality."
        ),
        "sort_order": 2,
    },
    {
        "slug": "guided-darshan",
        "icon": "sparkles",
        "title": "Guided Puja & Darshan Support",
        "description": (
            "On-ground coordination for temple timings, VIP/protocol guidance, Sandhya Aarti, "
            "and traditional ritual arrangements with trusted priests."
        ),
        "sort_order": 3,
    },
    {
        "slug": "doorstep-transfers",
        "icon": "map-pin",
        "title": "Railway, Airport & Hotel Pickup",
        "description": (
            "Punctual doorstep transfers from Indore Junction, Devi Ahilya Airport, Ujjain "
            "Station, or your hotel for completely stress-free arrivals."
        ),
        "sort_order": 4,
    },
    {
        "slug": "family-senior-care",
        "icon": "heart",
        "title": "Senior Citizen & Family Care",
        "description": (
            "Unhurried itineraries designed around elders and multi-generational families, "
            "minimizing walking distances and offering dedicated travel assistance."
        ),
        "sort_order": 5,
    },
    {
        "slug": "custom-itineraries",
        "icon": "compass",
        "title": "Custom Multi-Stop Circuits",
        "description": (
            "Flexible 1-day, 1N/2D, or extended pilgrimages tailored to your arrival times, "
            "sacred dates, group size, and personal devotion."
        ),
        "sort_order": 6,
    },
]


def get_db() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with DB_LOCK, get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS packages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                category_label TEXT NOT NULL,
                duration_badge TEXT NOT NULL,
                eyebrow TEXT NOT NULL,
                image TEXT NOT NULL,
                summary TEXT NOT NULL,
                description TEXT NOT NULL,
                highlights_json TEXT NOT NULL,
                inclusions_json TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                icon TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ref_code TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                package_slug TEXT,
                package_title TEXT NOT NULL,
                travel_date TEXT,
                travelers INTEGER NOT NULL DEFAULT 2,
                pickup_location TEXT,
                special_requests TEXT,
                status TEXT NOT NULL DEFAULT 'New',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS newsletter (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        # Upsert seed packages so they are always present and accurate
        for pkg in SEED_PACKAGES:
            conn.execute(
                """
                INSERT INTO packages (
                    slug, title, category, category_label, duration_badge, eyebrow,
                    image, summary, description, highlights_json, inclusions_json, sort_order
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(slug) DO UPDATE SET
                    title=excluded.title,
                    category=excluded.category,
                    category_label=excluded.category_label,
                    duration_badge=excluded.duration_badge,
                    eyebrow=excluded.eyebrow,
                    image=excluded.image,
                    summary=excluded.summary,
                    description=excluded.description,
                    highlights_json=excluded.highlights_json,
                    inclusions_json=excluded.inclusions_json,
                    sort_order=excluded.sort_order
                """,
                (
                    pkg["slug"],
                    pkg["title"],
                    pkg["category"],
                    pkg["category_label"],
                    pkg["duration_badge"],
                    pkg["eyebrow"],
                    pkg["image"],
                    pkg["summary"],
                    pkg["description"],
                    json.dumps(pkg["highlights"], ensure_ascii=False),
                    json.dumps(pkg["inclusions"], ensure_ascii=False),
                    pkg["sort_order"],
                ),
            )

        for svc in SEED_SERVICES:
            conn.execute(
                """
                INSERT INTO services (slug, icon, title, description, sort_order)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(slug) DO UPDATE SET
                    icon=excluded.icon,
                    title=excluded.title,
                    description=excluded.description,
                    sort_order=excluded.sort_order
                """,
                (svc["slug"], svc["icon"], svc["title"], svc["description"], svc["sort_order"]),
            )
        conn.commit()


def serialize_package(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "slug": row["slug"],
        "title": row["title"],
        "category": row["category"],
        "categoryLabel": row["category_label"],
        "durationBadge": row["duration_badge"],
        "eyebrow": row["eyebrow"],
        "image": row["image"],
        "summary": row["summary"],
        "description": row["description"],
        "highlights": json.loads(row["highlights_json"]),
        "inclusions": json.loads(row["inclusions_json"]),
    }


def serialize_inquiry(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "refCode": row["ref_code"],
        "fullName": row["full_name"],
        "phone": row["phone"],
        "email": row["email"] or "",
        "packageSlug": row["package_slug"] or "",
        "packageTitle": row["package_title"],
        "travelDate": row["travel_date"] or "",
        "travelers": row["travelers"],
        "pickupLocation": row["pickup_location"] or "",
        "specialRequests": row["special_requests"] or "",
        "status": row["status"],
        "createdAt": row["created_at"],
    }


def is_valid_email(value: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value.strip()))


def clean_text(value: Any, max_len: int = 300) -> str:
    return str(value or "").strip()[:max_len]


def generate_ref_code(row_id: int) -> str:
    year = dt.datetime.now().year
    return f"TVM-{year}-{1000 + row_id}"


class TattvamRequestHandler(BaseHTTPRequestHandler):
    server_version = "TattvamHTTP/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        timestamp = dt.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {self.address_string()} - {format % args}")

    def send_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")

    def send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_security_headers()
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self) -> tuple[dict[str, Any] | None, str | None]:
        raw_len = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_len)
        except ValueError:
            return None, "Invalid Content-Length header."
        if length <= 0 or length > 65536:
            return None, "Request body must be between 1 and 65536 bytes."
        try:
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, "Malformed JSON payload."
        if not isinstance(data, dict):
            return None, "JSON payload must be an object."
        return data, None

    def serve_static(self, req_path: str) -> None:
        decoded = unquote(req_path)
        if decoded in ("/", "", "/index.html"):
            target = (STATIC_DIR / "index.html").resolve()
        else:
            rel = decoded.lstrip("/").replace("\\", "/")
            target = (STATIC_DIR / rel).resolve()

        # Prevent path traversal outside static directory
        if STATIC_DIR.resolve() not in target.parents and target != STATIC_DIR.resolve():
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "Access denied."})
            return

        if not target.is_file():
            # SPA fallback only for extension-less routes like /admin or /packages
            if "." not in Path(decoded).name:
                target = (STATIC_DIR / "index.html").resolve()
            else:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "File not found."})
                return

        mime, _ = mimetypes.guess_type(str(target))
        if target.suffix == ".svg":
            mime = "image/svg+xml"
        elif target.suffix == ".js":
            mime = "application/javascript; charset=utf-8"
        elif target.suffix == ".css":
            mime = "text/css; charset=utf-8"
        elif target.suffix == ".html":
            mime = "text/html; charset=utf-8"
        elif not mime:
            mime = "application/octet-stream"

        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        cache = "no-cache" if target.suffix in (".html", ".js", ".css") else "public, max-age=3600"
        self.send_header("Cache-Control", cache)
        self.send_security_headers()
        self.end_headers()
        self.wfile.write(data)

    # ---- HTTP Verbs ----

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/api/health":
            self.send_json(HTTPStatus.OK, {"status": "ok", "brand": SITE_CONFIG["brandName"]})
            return

        if path == "/api/config":
            self.send_json(HTTPStatus.OK, SITE_CONFIG)
            return

        if path == "/api/packages":
            category = clean_text(params.get("category", [""])[0], 60).lower()
            query = clean_text(params.get("q", [""])[0], 100).lower()
            with DB_LOCK, get_db() as conn:
                if category and category != "all":
                    rows = conn.execute(
                        "SELECT * FROM packages WHERE category = ? ORDER BY sort_order ASC",
                        (category,),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT * FROM packages ORDER BY sort_order ASC"
                    ).fetchall()
            items = [serialize_package(r) for r in rows]
            if query:
                items = [
                    item
                    for item in items
                    if query in item["title"].lower()
                    or query in item["summary"].lower()
                    or any(query in h.lower() for h in item["highlights"])
                ]
            self.send_json(HTTPStatus.OK, {"packages": items, "total": len(items)})
            return

        if path.startswith("/api/packages/"):
            slug = clean_text(path.removeprefix("/api/packages/"), 100)
            with DB_LOCK, get_db() as conn:
                row = conn.execute("SELECT * FROM packages WHERE slug = ?", (slug,)).fetchone()
            if not row:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Package not found."})
                return
            self.send_json(HTTPStatus.OK, {"package": serialize_package(row)})
            return

        if path == "/api/services":
            with DB_LOCK, get_db() as conn:
                rows = conn.execute("SELECT * FROM services ORDER BY sort_order ASC").fetchall()
            items = [
                {
                    "id": r["id"],
                    "slug": r["slug"],
                    "icon": r["icon"],
                    "title": r["title"],
                    "description": r["description"],
                }
                for r in rows
            ]
            self.send_json(HTTPStatus.OK, {"services": items})
            return

        if path == "/api/inquiries":
            status_filter = clean_text(params.get("status", [""])[0], 40)
            with DB_LOCK, get_db() as conn:
                if status_filter and status_filter in ALLOWED_STATUSES:
                    rows = conn.execute(
                        "SELECT * FROM inquiries WHERE status = ? ORDER BY id DESC",
                        (status_filter,),
                    ).fetchall()
                else:
                    rows = conn.execute("SELECT * FROM inquiries ORDER BY id DESC").fetchall()
                counts = {
                    s: conn.execute(
                        "SELECT COUNT(*) FROM inquiries WHERE status = ?", (s,)
                    ).fetchone()[0]
                    for s in ALLOWED_STATUSES
                }
            self.send_json(
                HTTPStatus.OK,
                {
                    "inquiries": [serialize_inquiry(r) for r in rows],
                    "counts": counts,
                    "total": sum(counts.values()),
                },
            )
            return

        if path.startswith("/api/"):
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
            return

        self.serve_static(path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/inquiries":
            data, err = self.read_json_body()
            if err or data is None:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": err or "Invalid request."})
                return

            full_name = clean_text(data.get("fullName"), 120)
            phone = clean_text(data.get("phone"), 30)
            email = clean_text(data.get("email"), 120)
            package_slug = clean_text(data.get("packageSlug"), 100)
            package_title = clean_text(data.get("packageTitle"), 160)
            travel_date = clean_text(data.get("travelDate"), 30)
            pickup_location = clean_text(data.get("pickupLocation"), 160)
            special_requests = clean_text(data.get("specialRequests"), 1000)

            try:
                travelers = int(data.get("travelers", 2))
            except (TypeError, ValueError):
                travelers = 0

            errors: dict[str, str] = {}
            if len(full_name) < 2:
                errors["fullName"] = "Please enter your full name."
            digits = re.sub(r"\D", "", phone)
            if len(digits) < 10 or len(digits) > 15:
                errors["phone"] = "Please enter a valid 10–15 digit phone or WhatsApp number."
            if email and not is_valid_email(email):
                errors["email"] = "Please enter a valid email address."
            if travelers < 1 or travelers > 50:
                errors["travelers"] = "Number of travelers must be between 1 and 50."

            if errors:
                self.send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Please review the highlighted fields.", "fields": errors},
                )
                return

            with DB_LOCK, get_db() as conn:
                if package_slug:
                    pkg_row = conn.execute(
                        "SELECT title FROM packages WHERE slug = ?", (package_slug,)
                    ).fetchone()
                    if pkg_row:
                        package_title = pkg_row["title"]
                if not package_title:
                    package_title = "Custom Sacred Yatra"

                created_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                temp_ref = f"TVM-TEMP-{os.urandom(4).hex()}"
                cur = conn.execute(
                    """
                    INSERT INTO inquiries (
                        ref_code, full_name, phone, email, package_slug, package_title,
                        travel_date, travelers, pickup_location, special_requests, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'New', ?)
                    """,
                    (
                        temp_ref,
                        full_name,
                        phone,
                        email or None,
                        package_slug or None,
                        package_title,
                        travel_date or None,
                        travelers,
                        pickup_location or "Indore (To be confirmed)",
                        special_requests or None,
                        created_at,
                    ),
                )
                new_id = int(cur.lastrowid)
                ref_code = generate_ref_code(new_id)
                conn.execute(
                    "UPDATE inquiries SET ref_code = ? WHERE id = ?", (ref_code, new_id)
                )
                conn.commit()
                saved = conn.execute(
                    "SELECT * FROM inquiries WHERE id = ?", (new_id,)
                ).fetchone()

            self.send_json(
                HTTPStatus.CREATED,
                {
                    "message": "Your yatra quote request has been received. Our concierge will reach out shortly.",
                    "inquiry": serialize_inquiry(saved),
                },
            )
            return

        if path == "/api/newsletter":
            data, err = self.read_json_body()
            if err or data is None:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": err or "Invalid request."})
                return
            email = clean_text(data.get("email"), 120).lower()
            if not is_valid_email(email):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Please enter a valid email address."})
                return

            created_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            with DB_LOCK, get_db() as conn:
                try:
                    conn.execute(
                        "INSERT INTO newsletter (email, created_at) VALUES (?, ?)",
                        (email, created_at),
                    )
                    conn.commit()
                    self.send_json(
                        HTTPStatus.CREATED,
                        {"message": "Thank you for subscribing to Tattvam seasonal yatra updates."},
                    )
                except sqlite3.IntegrityError:
                    self.send_json(
                        HTTPStatus.OK,
                        {"message": "You are already subscribed to Tattvam updates."},
                    )
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})

    def do_PATCH(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/inquiries/"):
            id_str = path.removeprefix("/api/inquiries/")
            if not id_str.isdigit():
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid inquiry ID."})
                return
            inquiry_id = int(id_str)
            data, err = self.read_json_body()
            if err or data is None:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": err or "Invalid request."})
                return
            status = clean_text(data.get("status"), 30)
            if status not in ALLOWED_STATUSES:
                self.send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": f"Status must be one of: {', '.join(ALLOWED_STATUSES)}."},
                )
                return
            with DB_LOCK, get_db() as conn:
                cur = conn.execute(
                    "UPDATE inquiries SET status = ? WHERE id = ?", (status, inquiry_id)
                )
                conn.commit()
                if cur.rowcount == 0:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Inquiry not found."})
                    return
                row = conn.execute(
                    "SELECT * FROM inquiries WHERE id = ?", (inquiry_id,)
                ).fetchone()
            self.send_json(HTTPStatus.OK, {"inquiry": serialize_inquiry(row)})
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/inquiries/"):
            id_str = path.removeprefix("/api/inquiries/")
            if not id_str.isdigit():
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid inquiry ID."})
                return
            inquiry_id = int(id_str)
            with DB_LOCK, get_db() as conn:
                cur = conn.execute("DELETE FROM inquiries WHERE id = ?", (inquiry_id,))
                conn.commit()
            if cur.rowcount == 0:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Inquiry not found."})
                return
            self.send_json(HTTPStatus.OK, {"deleted": True, "id": inquiry_id})
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})


def main() -> None:
    mimetypes.init()
    init_db()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), TattvamRequestHandler)
    print(f"TATTVAM server running at http://{host}:{port}")
    print(f"SQLite database: {DB_PATH}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down TATTVAM server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
