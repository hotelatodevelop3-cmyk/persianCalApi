# Persian Calendar API

A Django-based API for converting between Gregorian and Shamsi (Jalali) dates, plus basic holiday and day info lookups.

## Features
- Convert Gregorian to Shamsi (Jalali) dates
- Convert Shamsi (Jalali) to Gregorian dates
- Get today's date in both calendars
- Holiday list endpoint backed by a Django model
- Day info endpoint (weekday names, holiday status)

## Endpoints
Base path: `/`

- `GET /`
  - Health message
- `GET /health`
  - Returns `{ "status": "ok" }`
- `GET /today`
  - Returns today in both calendars
- `POST /convert/gregorian-to-shamsi`
- `POST /convert/shamsi-to-gregorian`
- `POST /convert/gregorian-to-jalali` (alias)
- `POST /convert/jalali-to-gregorian` (alias)
- `GET /holidays/`
  - List holidays from the database
- `POST /day-info/`
  - Returns weekday names, converted dates, and holiday info

## Request Body (POST endpoints)
JSON payload:
```
{
  "year": 2026,
  "month": 2,
  "day": 26
}
```

For `POST /day-info/`, you can also pass:
```
{
  "calendar": "gregorian",
  "year": 2026,
  "month": 2,
  "day": 26
}
```
Valid calendar values: `gregorian`, `georgian` (alias), `persian`, `shamsi`, `jalali`.

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
```
pip install -r requirements.txt
```
3. Run migrations:
```
python manage.py migrate
```

## Run
```
python manage.py runserver
```
Server default: `http://127.0.0.1:8000/`

## Holiday Data
Holidays are stored in the `Holiday` model in `core/models.py`. You can add entries via Django admin (`/admin/`) after creating a superuser:
```
python manage.py createsuperuser
```

## Notes
- `DEBUG` is enabled in `shamsi_api/settings.py`.
- Database is SQLite (`db.sqlite3`).
