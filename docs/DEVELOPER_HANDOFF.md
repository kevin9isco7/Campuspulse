# Campus Pulse Developer Handoff

This project is a Django + MySQL website for the Campus Pulse ministry. It combines a public-facing ministry site with a custom dashboard where admins can edit most site content.

For production hosting architecture, see [Deployment architecture](DEPLOYMENT_ARCHITECTURE.md).

## Quick Start

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set the database values.

3. Create the database:

   ```sql
   CREATE DATABASE campus_pulse_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

4. Run migrations:

   ```bash
   python manage.py migrate
   ```

5. Create an admin:

   ```bash
   python manage.py createsuperuser
   ```

6. Start the server:

   ```bash
   python manage.py runserver
   ```

## App Map

- `core`: public pages, homepage, about, leadership profiles, contact, join, search, global site settings.
- `dashboard`: custom content management dashboard and admin access request flow.
- `ministries`: ministry list/detail pages and ministry interest forms.
- `events`: event list/detail pages and event registration forms.
- `leadership`: leader records with optional phone, WhatsApp, and email fields.
- `communications`: contact form submissions.
- `members`: join requests from the public Join page.
- `gallery`, `devotions`, `prayers`, `testimonies`, `alumni`: content models managed through the dashboard.

## Important Public Flows

- `/` renders the homepage from `templates/core/home.html`.
- `/ministries/` lists ministries. Each card opens `/ministries/<id>/`.
- `/ministries/<id>/` shows ministry details, video interest cards, and a ministry-specific interest form.
- `/about/` shows the story and steward portrait cards. Each portrait opens a leader profile.
- `/leadership/<slug>/` shows a leader/steward profile with WhatsApp, direct call, email, and office contact actions.
- `/join/` saves a `JoinRequest`.
- `/contact/` saves a `ContactMessage`.
- `/events/<slug>/` saves `EventRegistration` entries.

## Dashboard

Dashboard routes live in `dashboard/urls.py` and `dashboard/views.py`.

The dashboard is driven by the `SECTIONS` dictionary in `dashboard/views.py`. To add a new dashboard section:

1. Create or choose a model.
2. Import it in `dashboard/views.py`.
3. Add it to `SECTIONS`.
4. Choose the fields that should appear in the table using `list_fields`.
5. Add `exclude` when a field should not be edited directly.

The dashboard overview has a `Needs Attention` panel. It is built in `overview()` using `attention_item()`. If a new model creates actionable submissions, add a new alert there.

## Editable Content

Admins can edit these through the dashboard:

- Website settings, including office phone, WhatsApp, email, social links, footer text.
- Ministries, including images, video title, video URL, coordinator, purpose.
- Leaders, including photo, biography, responsibilities, phone, WhatsApp, email.
- Events, gallery items, devotions, testimonies, alumni, members, contact messages, and prayer requests.

## Contact Buttons

Leader profile contact buttons come from:

- Leader phone/WhatsApp/email first.
- Website Settings phone/WhatsApp/email as fallback.
- Contact page as final fallback.

To make WhatsApp/direct call buttons appear, add numbers in either:

- `Dashboard -> Leadership -> leader record`, or
- `Dashboard -> Website Settings`.

## Visual Assets

Most generated/Stitch image assets are in:

```text
static/img/stitch/
```

Ministry cards use uploaded ministry images first. If none exists, they use rotating Stitch fallback images.

## Styling Notes

The main stylesheet is:

```text
static/css/site.css
```

Auth pages also load:

```text
static/css/auth.css
```

The CSS has several important named regions:

- Hero and public layout styles.
- Dashboard shell and dashboard alert styles.
- Auth portal styles.
- Gallery and media grid styles.
- Ministry detail, video interest, and leader profile styles.

Keep new styles grouped near the related existing section. Avoid putting unrelated styles at the bottom unless they are responsive overrides.

## Testing Checklist

Run this after meaningful changes:

```bash
python manage.py check
python manage.py migrate --check
```

Then manually verify:

- `/`
- `/ministries/`
- one `/ministries/<id>/`
- `/about/`
- `/leadership/`
- one `/leadership/<slug>/`
- `/join/`
- `/contact/`
- `/dashboard/login/`
- `/dashboard/`

For form changes, submit test data and confirm it appears in the related dashboard section.
