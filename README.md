# Campus Pulse Ministry Website

A Django and MySQL website for Campus Pulse, the Christian student ministry under the Christian Union of Ndejje University.

## Developer Handoff

Start here for the full project map:

- [Developer handoff](docs/DEVELOPER_HANDOFF.md)
- [Deployment architecture](docs/DEPLOYMENT_ARCHITECTURE.md)

Those documents explain the app structure, dashboard sections, editable content, contact button behavior, media assets, deployment shape, and the testing checklist.

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your MySQL credentials.
4. Create the database: `CREATE DATABASE campus_pulse_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
5. Run migrations: `python manage.py migrate`
6. Create a dashboard user: `python manage.py createsuperuser`
7. Run the site: `python manage.py runserver`

The site runs at `http://127.0.0.1:8000/`.

## Current Build

This first pass establishes the Django architecture, MySQL-ready settings, Campus Pulse visual system from Stitch, a production-style homepage, content models, and a custom dashboard shell.

## High-Level Structure

- `core/`: public site pages, homepage, join/contact forms, leader profile pages, and site settings.
- `dashboard/`: custom admin dashboard for managing site content.
- `ministries/`: ministry cards, detail pages, video interest section, and ministry interest forms.
- `events/`: event list/detail pages and event registration forms.
- `templates/`: shared and app-specific templates.
- `static/css/site.css`: main public/dashboard styling.
- `static/css/auth.css`: dashboard login/signup portal styling.
- `static/img/stitch/`: Stitch-exported/generated visual assets.

## Dashboard Notes

Most dashboard pages are generated from the `SECTIONS` map in `dashboard/views.py`. If another developer needs to add a dashboard-managed model, they should add it there and define the table fields with `list_fields`.

The dashboard overview includes a `Needs Attention` panel for new registrations, contact messages, member requests, admin access requests, prayer follow-ups, ministry interests, and testimony approvals.
