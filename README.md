<div align="center">

# Axiolift

**Workouts, nutrition and sleep in one fast, installable web app.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask)
![Vue](https://img.shields.io/badge/Vue-3-42b883?logo=vuedotjs&logoColor=white)
![Postgres](https://img.shields.io/badge/Postgres%20%7C%20SQLite-336791?logo=postgresql&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-installable-5a0fc8)
![Licence](https://img.shields.io/badge/licence-all%20rights%20reserved-red)

</div>

> **Proprietary software.** The code is public to view only. Copying, redistributing or deploying it is not permitted without written permission. See [LICENSE](LICENSE).

## What it does

| Area | Highlights |
|---|---|
| **Guided workouts** | Start a routine, pick each exercise, tick off sets, optional rest timer with hydration tips |
| **Routines and splits** | Exact reps per set, Push/Pull/Legs, Upper/Lower, custom splits, 200+ exercises with demo videos |
| **Nutrition** | 400+ foods (Indian, British, American, Middle Eastern and more), 5-meal diary, calorie and macro targets, photo-based calorie estimate |
| **Progress** | Volume, personal records, estimated 1RM, powerlifting Big 3, body-weight trend |
| **Sleep and habits** | Sleep log, water, creatine and caffeine checklist |
| **Accounts** | Email or Google sign-in, recovery code, JSON export and full account deletion |
| **Installable** | PWA for iPhone, Android and desktop, works from one codebase |

## Tech stack

- **Backend:** Flask 3, REST API, signed tokens, SQLite locally and Neon Postgres in production
- **Frontend:** Vue 3 (no build step), hand-written CSS, SVG charts, service worker
- **Hosting:** Vercel (serverless Python) with a Postgres database
- **Tests:** `python -m unittest discover -s tests -t .`

## Project structure

```
api/            Vercel serverless entry point
public/         Frontend: app.js, styles, service worker, icons, manifest
app.py          Flask API and business logic
db.py           SQLite / Postgres adapter
schema/        Database schema (additive migrations only)
seed_*.py       Food and exercise catalogues
docs/SETUP.md   Environment variables, deployment and Google sign-in setup
tests/         Automated tests
```

## Run locally (for evaluation)

```bash
cd fitpulse
pip install -r requirements.txt
python app.py        # http://127.0.0.1:5000
```

Deployment and configuration are covered in [docs/SETUP.md](fitpulse/docs/SETUP.md).

## Privacy and safety

Passwords are hashed, every query is scoped to the signed-in user, and users can export or delete all their data. Nutrition values are estimates, and Axiolift gives no medical advice.

## Copyright

© 2026 Aditya Menon. All rights reserved. "Axiolift" and its logo are the property of the author.
