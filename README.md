# DioniWines

## Live Demo

- [English version](https://dioniwines.eu.pythonanywhere.com/)
- [Greek version](https://dioniwines.eu.pythonanywhere.com/greek/)

The live demo is hosted on PythonAnywhere and runs with a fully functional Django backend and persistent SQLite storage.

I built DioniWines as a bilingual Django portfolio project for a fictional wine business. It combines a responsive product site with account management, image uploads, feedback, and a complete workflow for submitting and reviewing sample orders.

## Features

- English and Greek homepages and account pages, with language switching.
- A responsive wine gallery backed by Django Admin. Gallery updates appear in both languages.
- City cards and moderated testimonials with photos.
- Account registration, sign-in, and personal order and feedback histories.
- Owner-only access to customer records and private uploads.
- A fictional demo dataset that creates no accounts, passwords, or orders.

## Technologies and architecture

I use Python 3.12 and Django 5.2 LTS. The `web` app contains the gallery, English views, and shared order and feedback models. The `greek` app provides the Greek routes, templates, and localized city entries. Both homepages use the same gallery template and image records. CSS and a small JavaScript file handle the responsive layout, sticky navigation, and scroll effects.

SQLite is the local development database. The production settings use PostgreSQL, Gunicorn, and WhiteNoise. Uploaded media has its own persistent directory and is served through permission-checked Django views.

## Run locally

Use Python 3.12. On macOS or Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_DEBUG=1
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

On Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Open [the English site](http://127.0.0.1:8000/) or [the Greek site](http://127.0.0.1:8000/greek/). The optional `seed_demo` command loads eight gallery images, four bilingual city entries, and three explicitly labeled fictional testimonials. It can be run again without duplicating those records. Leave it out to start with an empty site. Use test information in the demo forms.

## Django Admin and dynamic content

Run `python manage.py createsuperuser` to create your own local staff account, then open [Django Admin](http://127.0.0.1:8000/admin/). Under **Web → Images**, upload a JPEG, PNG, or WebP file and add an accessible title. Adding, editing, or deleting a record updates both galleries. The homepages show an empty state when no valid images are available.

I manage English and Greek city captions in their respective **City details** sections. Feedback remains private until a staff member enables **Show**. Editing submitted feedback returns it to moderation. The demo has no shared administrator credentials.

## Screenshots

| English desktop | Greek mobile |
| --- | --- |
| ![English DioniWines homepage on a desktop browser](docs/screenshots/en-desktop.jpg) | ![Greek DioniWines homepage on a mobile viewport](docs/screenshots/el-mobile.jpg) |

![Database-driven wine gallery populated with synthetic demo images](docs/screenshots/gallery.jpg)

## Demo and deployment

The demo is available online and can also be run locally. The app-concept badges are graphics for the portfolio. Order submission demonstrates the workflow without processing sales or payments, and the contact form illustrates the interaction without sending a message. I keep real customer data and shared administrator credentials out of the demo.

See [deployment instructions](docs/deployment.md) for running Django with PostgreSQL and persistent media.

## Testing

With `DJANGO_DEBUG=1` in your environment, run:

```text
python -m pip check
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The test suite covers both languages, Django Admin gallery changes, image validation, permissions, CSRF, and synthetic demo setup. The Django test runner creates a separate test database.

## Original Development

I originally designed and developed this Django-based project by hand, without AI-assisted coding tools, drawing inspiration from Jonas Schmedtmann's Omnifood project.

I extended the original concept into a full-stack web application using Python and Django, incorporating database-driven content, user authentication, order management, feedback and administrative functionality.

## Restoration and improvements

In 2026 I restored the project with AI assistance. I replaced the legacy imagery, built a database-driven bilingual gallery, upgraded Python and Django, and tightened authentication, media permissions, upload validation, and deployment settings. I preserved the original project's bilingual structure, order and feedback workflows, and visual direction. The restored portfolio version begins with a fresh Git history and an empty database.

## Acknowledgments and third-party credits

I drew inspiration from Jonas Schmedtmann's [Omnifood course project](https://github.com/jonasschmedtmann/html-css-course#q9-i-want-to-put-these-projects-in-my-portfolio-is-that-allowed). His FAQ permits self-built course projects in portfolios. The front end retains adapted course-era layout and styling. Bootstrap CSS, Bootstrap Icons, Normalize.css, Responsive Grid System, and Lato retain their respective credits and terms. See [Third-party notices](THIRD_PARTY_NOTICES.md).

The replacement imagery and fictional portraits were generated for the 2026 restoration. I do not claim ownership of third-party code, artwork, marks, or the places depicted. No blanket open-source license is asserted for the mixed-origin project.
