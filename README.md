# TATTVAM — Beyond Travel, Into Tradition

A full-stack luxury sacred pilgrimage web application built with **HTML, CSS, JavaScript**, and a zero-dependency **Python (`http.server` + `sqlite3`)** backend.

## Features

- **Faithful Brand Experience**: Deep midnight navy (`#091428`), champagne gold (`#D4AF5A`), warm ivory (`#FAF7F0`), Roman engraved serif headings (`Cinzel`), italic serif tagline (`Cormorant Garamond`), and clean sans-serif body typography (`Plus Jakarta Sans`).
- **Curated Yatra Packages**:
  - Kubereshwar Dham & Maa Baglamukhi (`1N / 2D Flexible`)
  - Ujjain Spiritual Darshan (`1 Day / 1N–2D`)
  - Omkareshwar & Narmada Yatra (`1 Day / 1N–2D`)
  - Complete 2N/3D 4-Stop Sacred Circuit (`2N / 3D`)
- **Interactive Package Detail Modal**: Highlights & stops list with gold location pins, soft cream `TYPICAL INCLUSIONS` 2×2 box, custom gold scrollbar, **Request Quote** button, and **Book on WhatsApp** link.
- **Responsive Mobile Drawer**: Matches the mobile navigation layout with `About Us`, `Our Services`, `Founder's Profile`, `Our Packages`, `Contact Us`, and the gold `Book Yatra` pill button.
- **Live Inquiry & Newsletter Backend**: Form submissions validate cleanly and persist to SQLite (`data/tattvam.db`) with generated booking reference codes (`TVM-YYYY-XXXX`).
- **Concierge Portal**: Click **Concierge Portal** in the footer to view, filter, update status (`New`, `Quoted`, `Confirmed`, `Completed`), and delete inquiries persisted in SQLite.

## Project Structure

```text
tattvam-web/
├── app.py                     # Python HTTP server + REST API + SQLite database
├── requirements.txt           # Zero external dependencies required
├── run.bat                    # One-click Windows launcher
├── data/                      # Auto-created SQLite DB (tattvam.db)
└── static/
    ├── index.html             # Semantic HTML + modals
    ├── css/
    │   └── styles.css         # Responsive luxury design system
    ├── js/
    │   └── app.js             # Frontend API client & interactive logic
    └── images/                # Bespoke offline-ready SVG illustrations
        ├── hero-sanctuary.svg
        ├── founder-crest.svg
        ├── pkg-kubereshwar.svg
        ├── pkg-ujjain.svg
        ├── pkg-omkareshwar.svg
        └── pkg-circuit.svg
```

## How to Run

### Option 1: Double-click `run.bat` (Windows)
Opens the server and prints the local URL.

### Option 2: Terminal
```powershell
cd "C:\Users\Gouransh ujjainiya\.gemini\antigravity\scratch\tattvam-web"
python app.py
```
If `python` isn't on your PATH, use the full path:
```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" app.py
```

Then open **http://127.0.0.1:8000** in your browser.

## Customizing Details

Edit the `SITE_CONFIG` dictionary at the top of `app.py` to update your phone number, WhatsApp number (digits only with country code), email address, operating hours, and founder profile.

> **Note:** Before deploying publicly, protect the `/api/inquiries` GET/PATCH/DELETE routes and the Concierge Portal with authentication, and serve behind HTTPS (e.g., Nginx or a WSGI/ASGI host).

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/config` | Brand, contact, and founder profile config |
| `GET` | `/api/services` | List curated hospitality services |
| `GET` | `/api/packages?category=&q=` | List/filter/search sacred yatra packages |
| `GET` | `/api/packages/<slug>` | Fetch single package details |
| `GET` | `/api/inquiries?status=` | List inquiries & status counts |
| `POST` | `/api/inquiries` | Create a new quote/booking inquiry |
| `PATCH` | `/api/inquiries/<id>` | Update inquiry status |
| `DELETE` | `/api/inquiries/<id>` | Delete an inquiry |
| `POST` | `/api/newsletter` | Subscribe an email to yatra updates |
