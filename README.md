# VX Services Limited website

Company website for VX Services Limited, built with Python, Django 5.2 LTS, Jinja2 and Three.js.
Preview: https://new.vxlimited.com

> Keep this repository private. The 3D model shows equipment and access control locations at GP House.

## What is inside

| Folder | What it holds |
| --- | --- |
| `vxweb/` | Settings and web addresses |
| `website/` | Pages, content types, admin panel, security, tests |
| `website/jinja2/site/` | Page templates (HTML) |
| `website/static/site/` | CSS, JavaScript, fonts and 3D pictures |
| `website/management/commands/` | `first_admin`, `new_design`, `add_catering`, `import_old` |
| `media/` | Uploaded pictures: team, clients, projects, services |
| `content/site-content.json` | Site text and lists, exported 31 December 2026 |
| `ui/` | Source of the 3D models |

`private/` is created on first run and is never committed. It holds the secret key, database, logs and server settings.

## Run it on your computer

Needs Python 3.13.

```bash
python -m venv venv
venv\Scripts\activate          # Windows. On Mac or Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py check          # creates private/site.json
```

Open `private/site.json` and set `"debug": true` and `"hosts": ["127.0.0.1", "localhost"]`. Then:

```bash
python manage.py migrate
python manage.py loaddata content/site-content.json
python manage.py first_admin you@vxlimited.com     # then open the link in private/first-login.txt
python manage.py runserver
```

Site: http://127.0.0.1:8000   Admin: http://127.0.0.1:8000/vx-admin/

## Change the 3D building

The model is `ui/src/gphouse.js`; lighting, camera and buttons are in `ui/src/scene.js`. Needs Node.js.

```bash
cd ui
npm install
npm run build        # writes website/static/site/scene.js
```

## Put a change on the server (cPanel)

1. Upload the changed files to `/home/vxlimite/vxweb/`.
2. If anything in `website/static` changed, run `manage.py collectstatic --noinput` in Setup Python App.
3. Press Restart in Setup Python App.

Never upload `private/` or `media/` from here over the ones on the server: those hold the live content.

## Checks and updates

- Tests: `python manage.py test`
- Security updates: `pip install -U "django==5.2.*" pillow nh3 jinja2 django-axes django-otp`, then `migrate`, `test`, restart.
- Going live: set `"preview": false`, the real `"hosts"` and `"contact_to"` in `private/site.json` on the server.
- Back up `private/` and `media/` on the server; together they hold all content.
