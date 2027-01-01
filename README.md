# Home Network Inventory

![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0-blue)
![Python: 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Backend: FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)
![Database: SQLite](https://img.shields.io/badge/database-SQLite-003B57)
![Platform: Raspberry Pi](https://img.shields.io/badge/platform-Raspberry%20Pi-C51A4A)
![Version: 0.1.11](https://img.shields.io/badge/version-0.1.11-success)

A self-hosted web application for tracking devices on a home network. It stores
information about devices, their network interfaces, IP addresses, Wi-Fi
networks, physical ports, credentials, services, and connections between
devices.

Supports **multiple homes** — an apartment, a country house, an office — each
with its own isolated inventory.

Designed to be simple enough for a home lab, but structured enough to keep the
inventory clean and searchable.

<img width="1280" height="640" alt="Home Network Inventory" src=".github/social-preview.png" />

---

## Features

- **Multiple homes** — every home has its own devices, networks, locations,
  and connections. Users see only the homes they are assigned to.
  - Home cards with optional photo and address
  - Admin-only creation, editing, and deletion
  - Per-user assignment
  - Delete a home when it has no devices (its reference data and map layout
    are removed with it)
- **Devices** — full inventory with a colour-coded device page:
  - basic info (hostname, human-readable name, description, type, vendor,
    model, location, active flag)
  - network interfaces with a per-type icon (Ethernet, Wi-Fi, Wi-Fi AP, WAN,
    virtual, VoIP, TR-069, physical ports)
  - IP addresses with four address types: `static`, `dhcp`, `reserved`, `external`
  - physical ports (WAN, LAN1, LAN2, …) mapped to interfaces
  - Wi-Fi networks the device broadcasts (SSID, band, encryption, password,
    guest network flag) with optional **MAC filtering** — off, whitelist or
    blacklist by device
  - DHCP pools the device serves
  - credentials (admin, ssh, wifi, camera, matter, other)
  - services (web UI, RTSP streams, HomeBridge, etc.)
  - **port forwarding** rules (see below)
  - free-form remarks
- **Device types** — active and passive types. An active type is a smart
  device and must have an IP address; a passive one (an unmanaged switch, a
  bridge) must not. Each type has its own icon, chosen from a built-in set,
  and a **Supports port forwarding** flag that enables the NAT block in the
  device form.
- **Port forwarding (NAT)** — rules are edited right in the device form:
  external port range, protocol (`tcp`, `udp` or `both`), target device of the
  current home or a manually entered IP, internal port range, NAT loopback
  (`None`, `Off`, `On`), description and an active flag. Overlapping external
  ranges are rejected. A device that is the target of another device's rule
  shows those **incoming forwards** on its own page.
- **Export** — export devices and connections to Excel (`.xlsx`, two sheets:
  Devices and Connections) or CSV (a ZIP with two CSV files) from the Devices
  list.
- **Backup and restore** — export the whole database to a JSON file and import
  it back (admin only, from the Choose a home page). Import replaces the
  current data.
- **Networks per interface** — a device can belong to several logical
  networks at once, because network membership is a property of each
  interface, not of the device. A router with LAN, WAN, and guest Wi-Fi has
  interfaces in three networks; a passive hub has none. In the device form,
  interfaces are grouped by network, and each group has its own
  **Add interface** button. Networks are logical: two networks may share the
  same CIDR but have different gateways (for example, `Home` on
  `192.168.1.1/24` and `Work` on `192.168.1.2/24`).
- **Connections** — physical and logical links between device ports, with
  cable colour/type and description. The list is grouped by source device, and
  each connection appears under both devices, marked with an incoming/outgoing
  arrow. Cross-home links are not permitted. The same page groups devices by
  location (drag & drop to move a device), by gateway, and lists Wi-Fi
  clients per network.
- **Topology** — an interactive network map built with Cytoscape.js. Locations
  are containers, devices are nodes with their type icons, physical and
  logical links are edges, and Wi-Fi relations are shown by badges. Devices
  that are physically one unit can be grouped visually into a coloured frame
  inside their location (map-only, one group per device). A click on a device
  opens a side panel with its ports, interfaces and IP addresses; the layout
  can be rearranged and saved per home.
- **Reference** — locations, networks, and **IP Ranges** per home, editable by
  any user with `Can edit`. IP Ranges is a free-form notepad of address ranges
  (name, start IP, end IP; ranges must not overlap and are not linked to
  devices or networks). Global lists (device types, vendors, models,
  credential types) are shared across all homes and can only be changed by
  admins. Each device type has a custom icon, chosen from a built-in set in the
  device type form. Full CRUD with reference-integrity checks.
- **Users** — multi-user with three independent permission flags for
  non-admin users, plus a switch for their own password:
  - `Can edit` — create, edit, delete devices and connections
  - `Can view passwords` — see device passwords
  - `Can change passwords` — change existing device passwords
  - `Can change own password` — change their own password
- **Profile** — per-user language (English / Russian) and theme
  (Auto / Light / Dark).
- **Help** — built-in guide with a table of contents, in English and Russian.

## Screenshots

### Devices list

![Devices list](docs/screenshots/02-devices-list.png)

### Device page

![Device page](docs/screenshots/03-device-view.png)

### Port forwarding

![Port forwarding](docs/screenshots/08-port-forwarding.png)

### Incoming port forwards

![Incoming port forwards](docs/screenshots/09-incoming-forwards.png)

### Wi-Fi MAC filtering

![Wi-Fi MAC filtering](docs/screenshots/14-wifi-mac-filter.png)

### Connections

![Connections](docs/screenshots/05-connections.png)

### Topology

![Topology](docs/screenshots/07-topology.png)

### Backup and restore

![Backup and restore](docs/screenshots/13-backup-restore.png)

### Device icon picker

![Device icon picker](docs/screenshots/25-icon-picker.png)

### Mobile view

![Devices list on a phone](docs/screenshots/30-mobile-devices.png)

### Dark theme

![Dark theme](docs/screenshots/32-dark-theme.png)

More screenshots are in [`docs/screenshots/`](docs/screenshots/).

## Tech stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2
- **Database**: SQLite
- **Templating**: Jinja2
- **Frontend**: Bootstrap 5 (CDN), Font Awesome 6 (CDN), Cytoscape.js 3.28
  (CDN, topology page), vanilla JS
- **Server**: Uvicorn
- **Sessions**: signed cookie via `itsdangerous` and Starlette's `SessionMiddleware`
- **Auth**: bcrypt password hashing for application users; device passwords are
  stored in plain text (by design — they need to be readable in the UI)

No frontend build step. No Node.js. No JavaScript framework.

## Requirements

- Python 3.11 or newer
- A Linux server (Raspberry Pi, VPS, home server — anything)
- Optional: nginx in front for HTTPS and a nicer domain

## Installation

### Quick start (development)

```bash
git clone https://github.com/<you>/HomeNetworkInventory.git
cd HomeNetworkInventory

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

python run.py
```

Open `http://127.0.0.1:8420/` in your browser. The default credentials are
`Admin` / `Admin`, and you will be forced to change the password on first
sign-in.

The SQLite database is created automatically on first start in
`data/home_network.db`; the same folder holds `data/settings.json` with the
generated session secret.

On first sign-in as admin, create your first home, then start adding devices.

### Production deployment

See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for a step-by-step guide for
running the application behind nginx with a systemd service and Let's Encrypt
TLS. Example configuration files are in [`docs/`](docs/).

## Configuration

Nothing secret lives in the source tree. Every setting is resolved at startup
in this order:

1. environment variable,
2. `data/settings.json` (created on first run),
3. built-in default.

| Setting | Environment variable | Default |
|---|---|---|
| Bind address | `HNI_HOST` | `127.0.0.1` |
| Bind port | `HNI_PORT` | `8420` |
| Database URL | `HNI_DATABASE_URL` | `sqlite:///<app>/data/home_network.db` |
| Session secret | `HNI_SESSION_SECRET` | generated on first run into `data/settings.json` |
| Session timeout | — | 2 hours (fixed) |

`data/` is created on first start and is never committed. If
`HNI_SESSION_SECRET` is not set anywhere, a strong value is generated
automatically and stored in `data/settings.json` (mode 0600).

## First run

1. Start the application.
2. Open the login page.
3. Sign in with `Admin` / `Admin`.
4. You will be forced to change the password.
5. Create your first home on the **Choose a home** page.
6. Inside the home, populate **Reference** — locations and networks (and,
   if useful, IP Ranges). Add
   global reference data once (device types, vendors, models, credential
   types) — it is shared across all homes.
7. Start adding devices. In the device form, interfaces are grouped by
   network, so assign each interface to a network by adding it under the
   corresponding group. Interfaces that do not belong to any network go
   into the **No network** group.

## Upgrading

On startup the application compares the SQLAlchemy models against the
actual SQLite database and **applies any missing tables or columns
automatically** — new tables are created and missing columns are added, so an
upgrade normally needs no manual step.

Before any destructive migration (rebuilding a table) the database is backed
up next to itself (`home_network.db.bak-YYYYMMDD-HHMMSS`).

The migration only **adds** missing columns. Extra columns that are no
longer used by the model are listed in the log but never dropped automatically —
remove them manually if you want. Databases are never recreated, so
existing data is preserved.

To back up or restore everything at once, use **Export** / **Import** on the
**Choose a home** page (admin only). The export is a single JSON file with all
tables, including home photos and device passwords in plain text.

To upgrade a local installation without losing data: keep the old
`data/` folder, unpack the new build into a fresh folder, and copy
`data/` over. Then run `start.bat` / `start.command`.

## Project structure

```
HomeNetworkInventory/
├── app/
│   ├── main.py             # FastAPI entry point and route wiring
│   ├── config.py           # Settings (environment -> data/settings.json -> default)
│   ├── database.py         # SQLAlchemy engine, session, Base
│   ├── migrate.py          # Manual migration helper (not used at runtime)
│   ├── core/               # Cross-cutting utilities
│   │   ├── backup.py       # Whole-database JSON export/import
│   │   ├── bootstrap.py    # Creates the default Admin user on first run
│   │   ├── constants.py    # Shared constants (roles, types, protocols)
│   │   ├── deps.py         # FastAPI dependencies (current_user, require_site, …)
│   │   ├── exceptions.py   # ValidationError
│   │   ├── export.py       # XLSX / CSV-ZIP export
│   │   ├── i18n.py         # Language detection and translation
│   │   ├── icons.py        # Available device icons
│   │   ├── logging.py      # Logging setup
│   │   ├── middleware.py   # CurrentSiteMiddleware
│   │   ├── schema_sync.py  # Self-healing schema sync and migration backups
│   │   ├── security.py     # bcrypt hashing
│   │   ├── templating.py   # Jinja2 render helper
│   │   ├── utils.py        # Small shared helpers
│   │   └── validation.py   # IP, MAC, hostname validators
│   ├── models/             # SQLAlchemy models (one file per entity)
│   ├── crud/               # Database operations with validation
│   ├── routers/            # HTTP endpoints (auth, sites, devices, …)
│   ├── templates/          # Jinja2 templates
│   ├── static/             # CSS, JS and the device icon font
│   └── locales/            # Translation files (en.json, ru.json)
├── .github/
│   └── social-preview.png  # GitHub social preview image
├── docs/                   # Deployment guide, example configs, screenshots
├── icons/                  # SVG sources and the font build script
├── requirements.txt
├── VERSION                 # Application version
├── run.py                  # Convenience launcher for development
└── LICENSE
```

## Security model

- Application user passwords are hashed with **bcrypt**.
- Sessions are signed cookies; the payload is not encrypted, but it cannot be
  tampered with without the `session_secret`. Only `user_id` and `last_seen`
  are stored.
- Device passwords (Wi-Fi, credentials, RTSP URLs) are stored **in plain text**
  and displayed in the UI. This is intentional: the tool is meant to be a
  living inventory, and hiding passwords behind yet another password would
  defeat the purpose. Do not expose this application to the public internet
  without strong authentication in front.
- Access control is enforced by three permission flags per non-admin user
  (see above), by the own-password switch, and by per-home assignment: a user
  only sees the homes they have been assigned to.
- Passwords of devices are never sent to the browser for users who lack the
  `Can view passwords` permission — the fields are rendered empty and disabled.
- Sign-in is rate limited: **5 attempts per IP per 60 seconds**. The counter
  lives in memory and resets when the service restarts.
- Session cookies are `HttpOnly`, `SameSite=Lax` and `Secure`: serve the app
  over HTTPS (or use `http://localhost`). Over plain HTTP from another host the
  browser will not send the cookie back.
- The JSON export contains device passwords in plain text, like the database
  itself — store backup files accordingly.

## Contributing

Issues and pull requests are welcome. For larger changes, please open an issue
first so we can discuss the approach.

## License

Licensed under the **GNU Affero General Public License v3.0**. See
[LICENSE](LICENSE) for the full text.

Copyright (C) 2026 Mike Petrichenko
