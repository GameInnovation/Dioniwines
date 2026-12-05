# Deploy the Django demo

I recommend a **Render Python web service with managed PostgreSQL and a persistent disk for uploaded media**. WhiteNoise serves collected static assets. Django serves gallery, city, and permitted customer images from the disk. Use a single application instance with a service-attached disk. If the demo later needs multiple instances, move uploaded media to a shared object-storage backend and keep customer images behind the same authorization checks.

A persistent disk requires a paid Render web service. Set up the deployment only after approving a plan. The build and start commands below do not require a published repository. A connected private repository works.

## Render configuration

1. Create a PostgreSQL database and a Python web service in the same region after cost approval.
2. Connect this repository, select `main`, and choose Python 3.12. Configure a disk mounted at `/opt/render/project/src/storage` for `DJANGO_MEDIA_ROOT`.
3. Configure the service variables below from the host dashboard. Do not copy real data into the service.
4. Set the build command to `pip install -r requirements.txt && python manage.py collectstatic --noinput`.
5. Run `python manage.py migrate --noinput` as a pre-deploy command. If the selected host setup has no pre-deploy command, run migrations once in the service shell before serving traffic.
6. Set the start command to `gunicorn killer.wsgi:application --bind 0.0.0.0:$PORT`.
7. If you want sample content, run `python manage.py seed_demo` in the running service's shell after deployment, where the media disk is mounted. Create a staff user only if you need private administration. Do not share the credentials or enable a public admin demo account.
8. With the host variables set, run `python manage.py check --deploy`. Load both language homepages over HTTPS and verify that gallery and static images return correctly.

| Variable | Production value |
| --- | --- |
| `DJANGO_DEBUG` | `0` or unset |
| `DJANGO_SECRET_KEY` | Generate a unique value with `python -c "import secrets; print(secrets.token_urlsafe(55))"` and store it as a secret. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames without a scheme. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated HTTPS origins if needed for your domain setup. |
| `DATABASE_URL` | The provider's PostgreSQL connection URL, stored as a secret. |
| `DJANGO_MEDIA_ROOT` | `/opt/render/project/src/storage` on Render. |
| `DJANGO_TRUST_PROXY_SSL_HEADER` | `1` only behind an HTTPS proxy that replaces forwarded protocol headers. |
| `DJANGO_HSTS_INCLUDE_SUBDOMAINS` | `1` only if all subdomains support HTTPS. |
| `DJANGO_HSTS_PRELOAD` | `1` only if your domain intentionally meets preload requirements. |

Back up PostgreSQL and the media disk separately. Before allowing general sign-ups, configure the hosting edge's request size and login rate limits. TLS and secure cookies are enforced in the Django production settings.

Provider documentation: [Deploy Django](https://render.com/docs/deploy-django), [persistent disks](https://render.com/docs/disks), and [Django deployment checks](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
