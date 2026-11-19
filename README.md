# Inventory Management App

A small inventory system built with Flask, SQLite, and server-rendered Jinja
templates. It includes session-based admin login, full CRUD for items and
categories, stock tracking, search, filters, pagination, and a dark cyan UI.

## Features

- Admin sign-in and sign-out with hashed passwords
- Dashboard with item/category counts, stock value, and low-stock alerts
- Item CRUD with code, name, category, price (IDR), stock, unit, and minimum stock
- Category CRUD with protection against deleting categories in use
- Search by name or code, filter by category and stock status, pagination
- CSRF protection on every form, parameterized SQL queries, server-side validation
- Responsive paper-and-ink theme with self-hosted fonts, no CDN or CSS framework

## Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/)

## Getting started

```powershell
uv sync
uv run flask --app app run --debug
```

Open <http://127.0.0.1:5000>.

The SQLite database (`inventory.db`) is created and seeded automatically on the
first run with an admin account, three categories, and eight sample items.

### Default admin account

| Username | Password |
| -------- | -------- |
| `admin`  | `admin123` |

The default password is for local/demo use only. Set `ADMIN_USERNAME` and
`ADMIN_PASSWORD` before the first run to seed different credentials, and set
`FLASK_SECRET_KEY` to a random value in any non-development environment.

### Environment variables

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `FLASK_SECRET_KEY` | development fallback | Session signing key |
| `ADMIN_USERNAME` | `admin` | Seeded admin username |
| `ADMIN_PASSWORD` | `admin123` | Seeded admin password |
| `DATABASE_PATH` | `inventory.db` | SQLite database location |

## Tests

```powershell
uv run pytest -q
```

The test suite covers authentication, CSRF enforcement, item/category CRUD,
validation errors, search, filters, pagination, dashboard statistics, and 404
handling. Tests use a temporary SQLite database and never touch `inventory.db`.

## Project structure

```
app.py                 Flask app factory, routes, validation, helpers
db.py                  SQLite connection handling and seed data
schema.sql             Database schema
templates/             Jinja templates (base layout, pages, forms)
static/css/style.css   Ledger design system: tokens, primitives, layout
static/fonts/          Self-hosted Newsreader, Public Sans, IBM Plex Mono (OFL)
static/js/app.js       Mobile sidebar, delete dialog, alerts, submit state
docs/design/           Brief, design system, loop log, before/after captures
tests/                 pytest suite with an isolated temporary database
inventory.db           Generated at runtime (ignored by git)
```

## Resetting the data

Stop the server, delete `inventory.db`, and start the app again. A fresh
database is created and seeded automatically.
