# Deployment and security guide

## Staging and release

Provision a Linux Python 3.12 application host, a managed PostgreSQL instance, a private persistent volume shared by application workers, an HTTPS domain and a trusted reverse proxy. GitHub Pages cannot run this server. Use separate staging and production credentials, databases and media directories. Configure the environment from .env.example in a secret manager. Set DHEPE_ENV to production, ORIGIN to the exact HTTPS origin without a path and SECRET_KEY to at least 50 random characters. Set DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT and a trusted CA for verify-full. Use PRIVATE_STORAGE outside the public web root. Configure SMTP_HOST, SMTP_PORT, SMTP_USER and SMTP_PASSWORD for optional outbound SMTP with STARTTLS. Forms save to the staff inbox and do not trigger mail.

Install dependencies in a fresh virtual environment. Back up before migrations. Use a deployment account for schema changes and least-privilege application credentials at runtime.

~~~sh
python -m pip install -r requirements.txt
python manage.py check --deploy
python manage.py migrate --noinput
python manage.py setup_roles
python manage.py collectstatic --noinput
python manage.py createsuperuser
gunicorn portal.wsgi:application --bind 127.0.0.1:8000 --workers 2 --timeout 60 --error-logfile -
~~~

Create the first superuser only once. Run under a process supervisor as an unprivileged account. Keep the application port private. Terminate TLS at the proxy and overwrite X-Forwarded-Proto with the actual scheme. Reject unknown hosts. Force HTTPS. Never serve PRIVATE_STORAGE as a public directory. WhiteNoise serves collected static assets.

## Security checks before opening access

- Validate HTTPS, secure cookies and redirects on staging. HSTS starts at one hour. Django deployment checks warn about subdomain coverage and preload. Confirm all subdomains are permanently HTTPS before extending HSTS or considering preload.
- Restrict admin access through an MFA-enabled gateway. Use unique credentials and verify group separation. Axes limits login attempts by username and client address. Check address handling behind the proxy. Enforce shared edge rate limits for sign-in, contact and uploads. The local form throttle is per process and may group proxy clients together.
- Set a proxy request limit just above 30 MB. Validate file scanning and quarantine with the host. Built-in signature and image checks do not constitute malware scanning. Review every file, include accessible alternatives and avoid personal data.
- Approve both language versions, facility evidence, clinical governance, privacy, terms, consent and a retention schedule. Configure routine deletion for messages, logs and expired sessions. Do not enable public intake before these approvals.
- Monitor errors and uptime. Send redacted exceptions to restricted logs. Avoid query strings, credentials, message bodies and IP addresses in access logs where possible. Audit staff access regularly. Run dependency and security reviews plus manual screen reader, real-device, media playback and load testing before launch.
- Smoke-test both languages, anonymous downloads, unpublished file denial, login failure, review and withdrawal after each release. Roll back to the previous commit if compatible with the schema. Restore a matched backup for incompatible changes.

## Backup and recovery

Use provider snapshots and encrypted daily backups of PostgreSQL and private files. Protect backups separately, monitor completion and retain only according to the approved schedule. Pause writes for a coordinated capture. Record the release commit and migration state. Use PostgreSQL client authentication through the environment or a protected password file.

~~~sh
pg_dump --format=custom --file=dhepe.dump --host="$DB_HOST" --port="$DB_PORT" --username="$DB_USER" "$DB_NAME"
tar -czf private.tar.gz -C "$PRIVATE_STORAGE" .
~~~

Run from a secure backup location outside the checkout. Test restoration to an empty isolated database and clean directory, using the matching application version. Never target the live database for drills.

~~~sh
pg_restore --exit-on-error --no-owner --host="$RESTORE_HOST" --username="$RESTORE_USER" --dbname="$RESTORE_DB" dhepe.dump
tar -xzf private.tar.gz -C "$RESTORE_STORAGE"
~~~

Point an isolated instance at the recovered resources. Check migrations, version counts, review history, file permissions, downloads and withdrawal. Record recovery time and destroy temporary sensitive copies under the retention policy.
