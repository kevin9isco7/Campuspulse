# Deployment Architecture

The intended production setup is:

```text
                    CAMPUS PULSE WEBSITE

                           VERCEL
                              |
                       Django + Python
                              |
             +----------------+----------------+
             |                                 |
       Online MySQL                    Cloud File Storage
             |                                 |
 Members, events,                      Posters, photos,
 devotions, alumni,                    gallery images,
 prayer requests                       leadership photos
```

## Responsibilities

### Vercel

Runs the Django application code.

Vercel should receive environment variables for:

- `SECRET_KEY`
- `DEBUG=False`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- Online MySQL credentials
- Cloud file storage credentials once a provider is chosen

### Online MySQL

Stores relational site data:

- Members and join requests
- Events and registrations
- Ministries and ministry interests
- Devotions
- Alumni
- Prayer requests
- Contact messages
- Leadership records
- Dashboard users and sessions

The current Django settings already support this through:

```text
DB_NAME
DB_USER
DB_PASSWORD
DB_HOST
DB_PORT
```

### Cloud File Storage

Stores uploaded files that should not live on Vercel's temporary filesystem:

- Event posters
- Gallery images
- Ministry images
- Leadership photos
- Site logo and favicon uploads

Do not rely on local `MEDIA_ROOT` for production uploads. Choose a provider such as Cloudinary, S3-compatible storage, Supabase Storage, or another hosted media service, then wire Django's storage backend to that provider.

## Production Environment Variables

Recommended production values:

```text
SECRET_KEY=replace-with-a-strong-secret
DEBUG=False
ALLOWED_HOSTS=your-domain.com,your-project.vercel.app
CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://your-project.vercel.app

DB_NAME=...
DB_USER=...
DB_PASSWORD=...
DB_HOST=...
DB_PORT=3306
```

Cloud storage values depend on the chosen provider. Keep them out of Git and configure them only in the deployment platform.

## Deployment Checklist

1. Provision online MySQL.
2. Add production database values to Vercel environment variables.
3. Choose and configure cloud file storage.
4. Set `DEBUG=False`.
5. Set `ALLOWED_HOSTS`.
6. Set `CSRF_TRUSTED_ORIGINS`.
7. Run migrations against the online database.
8. Create the first dashboard superuser.
9. Test public forms:
   - Join request
   - Contact message
   - Event registration
   - Ministry interest
10. Test dashboard uploads after cloud storage is connected.
