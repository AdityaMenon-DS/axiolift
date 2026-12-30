# Axiolift: setup and deployment guide

**A free workout, calorie and sleep tracker that installs on your phone.**

Log your lifts, track what you eat across four cuisines, record your sleep, and see simple insights built only from your own data. Built with Flask, Vue 3 and SQLite/Postgres. No build step, no ads, no tracking.

> Started as a capstone project (Digital Humanities & Data Skills minor), now free for anyone to use and learn from.

## Features

**Workouts**
- Log exercises, sets, reps, weight, date and notes
- 59-exercise library with muscle-group and equipment tags, plus your own custom exercises
- Every exercise has a ▶ demo video (YouTube) so you can check your form
- Reusable routines (Push / Pull / Legs starters included), full session history you can edit or delete
- Progress tracking: volume, personal records, estimated 1RM, weekly streak

**Release 2 additions**
- Water tracker with a goal by training goal and weight (about 2 L maintaining, up to ~4 L bulking)
- Optional creatine checklist (3 g on top of the ~2 g the body and food provide)
- Body weight log with a trend line and pace feedback for cut / maintain / bulk
- 5 meals a day: breakfast, mid-morning, lunch, snacks, dinner
- Community foods: share a food so everyone can find it, shown with the author's name and searchable by it (limits: 5 shares a day, no duplicates, reportable)
- Workout splits (Push/Pull/Legs, Upper/Lower, Bro split, or your own muscles and equipment), all optional; searchable exercise picker with custom exercises; workout history search
- Powerlifting big 3 estimated 1RM (squat, bench, deadlift) and total; session volume removed
- Password recovery with a recovery code, change password, and a daily checklist on the dashboard

**Nutrition**
- Goal calculator (Settings): choose cut, maintain or bulk, enter sex, age, height, weight and training level, and get daily calories, protein, carbs and fats (Mifflin-St Jeor BMR x activity; cut -20%, bulk +10%; protein 1.8-2.2 g/kg). Or type your own targets. Progress bars on Nutrition and Dashboard
- Meal diary (breakfast, lunch, dinner, snacks)
- 143 foods across Indian, American, European/Western and Arabic/Middle Eastern cuisines, plus custom foods
- Calories against your personal daily target, macros where available
- Values are approximate estimates, not medical advice

**Sleep**
- Bedtime and wake time (handles sleeping past midnight), quality rating, notes, weekly trends

**Dashboard**
- Plain-language insights from your own logs, such as "your squat volume is up 12% this month". No scores, no judgement.

**Privacy**
- Hashed passwords, signed login tokens, every query scoped to your account
- Download all your data as JSON, or delete your account and everything in it from Settings

**On your phone**
- Installable web app (PWA): home-screen icon, full-screen, phone-first layout
- Works on iPhone, Android and desktop from one codebase

## Quick start (local)

```bash
git clone <this-repo-url>
cd fitpulse
pip install -r requirements.txt
python app.py                  # http://127.0.0.1:5000
```

The SQLite database is created and seeded on first start. Create an account on the login screen.

The frontend loads Vue 3 from the unpkg CDN and fonts from Google Fonts, so the first load needs internet.

Run the tests: `python -m unittest discover -s tests -t . -v`

## Deploy to Vercel (use it on your phone)

Vercel can't keep a SQLite file, so production uses Postgres. Locally nothing changes: SQLite is used whenever `DATABASE_URL` isn't set.

1. Push this repo to GitHub.
2. On [vercel.com](https://vercel.com): **Add New → Project**, import the repo, framework preset **Other**, leave build settings empty.
3. **Storage → Create → Neon (Postgres)** and connect it to the project. This adds `DATABASE_URL` automatically.
4. **Settings → Environment Variables:** add `FITPULSE_SECRET` with a long random string (`python -c "import secrets;print(secrets.token_hex(32))"`). Keep it private; changing it later logs everyone out.
5. **Deploy** (redeploy if you added the variables afterwards). Tables and seed data are created on the first request.
6. Open `https://<your-project>.vercel.app` on your phone, then add it to the home screen:
   - iPhone: Safari → Share → **Add to Home Screen**
   - Android: browser menu → **Install app**

Your data lives in your own Neon database, so your phone and laptop show the same account. The app shell is cached, but your data is not: logging needs an internet connection.

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Flask 3 REST API under `/api` |
| Database | SQLite locally, Postgres (Neon) on Vercel, 9 tables with foreign keys, CHECK/UNIQUE constraints and indexes |
| Frontend | Vue 3 (global build from CDN), hand-drawn SVG charts, no bundler |
| Auth | Werkzeug password hashing, signed 30-day bearer tokens |
| Mobile | PWA: web manifest, service worker, safe-area aware CSS |
| Tests | `unittest` with the Flask test client (9 tests) |

## Project layout

```
app.py          Flask app: auth, REST API, dashboard maths, serves the frontend
db.py           SQLite locally / Postgres on Vercel (same SQL, translated)
schema.sql      Database schema
seed_data.py    Exercises, demo video IDs, 143-food catalogue, partner concept items
tests/          API and release tests
schema_v2.sql   Release 2 tables (additive)
schema_v3.sql   Caffeine table (additive)
api/index.py    Vercel serverless entry point
vercel.json     Vercel routing
public/
  index.html, style.css, app.js     The Vue app
  manifest.webmanifest, sw.js, icons/   Installable-app files
```

## How the numbers are calculated

- **Total volume** = Σ (weight × reps) over all logged sets
- **Personal record** = heaviest weight logged for an exercise (also shows best session volume and best estimated 1RM)
- **Estimated 1RM** = Epley formula: weight × (1 + reps / 30)
- **Weekly streak** = consecutive Monday-start weeks with at least one session; the current week doesn't break it until it ends
- **Sleep duration** = (wake − bed) mod 24 h, one entry per night

## Notes and limitations

- Nutrition values are approximate estimates, not from a single source. Check them against IFCT or USDA before relying on them. Axiolift is not medical or dietetic advice.
- Exercise demo videos are third-party YouTube content shown for reference. If one won't play in the popup, use the "Open on YouTube" button.
- The **Partner** page is a proposed concept for the capstone. Axiolift is not affiliated with or endorsed by Gymshark, there is no partnership, and `FITPULSE10` is **not** an active discount code. Product links open Gymshark's real site for reference; prices and stock are Gymshark's, and seasonal colours get retired, so some links may go out of stock.
- Changing the weight unit in Settings doesn't convert past entries.
- No password reset or email verification yet.

## Roadmap ideas

Barcode scanning, wearable sync, password reset, offline logging, charts export.

## Contributing

Issues and pull requests are welcome. Please keep the app free of ads and tracking.

## Google sign-in (optional)

1. Google Cloud Console → *APIs & Services* → *Credentials* → **Create credentials → OAuth client ID** → type **Web application**.
2. Under **Authorized JavaScript origins** add your site, e.g. `https://fitpulse101.vercel.app` (and `http://localhost:5000` for local testing). No redirect URI is needed.
3. Copy the **Client ID** and add it in Vercel → *Settings → Environment Variables* as `GOOGLE_CLIENT_ID`, then redeploy.

The "Continue with Google" button appears automatically once `GOOGLE_CLIENT_ID` is set. The server checks every Google token itself (right app, verified email, not expired). A Google sign-in with an email that already has a Axiolift account signs into that same account, so no data is duplicated.

## Shared library (release 3)

Custom **exercises** and **foods** are shared with every member: anyone can search them (by name or by the name of whoever added them) and each name exists only once, so there is never a pile of duplicates. Limits: 5 new items a day per person, link/spam checks, and shared foods can be reported (3 reports hide a food). When someone deletes their account, the foods and exercises they shared stay for the people who use them, shown as "Former member". Foods and exercises that members had saved privately before this release are shared automatically unless the name is already taken (those stay private).

## Colour themes

Settings → Appearance lets each person pick one of 8 themes (Slate, Forest, Ocean, Ember, Plum, Mono, Paper, Daylight) and switch the animated background off. The choice is saved on that device. To add a theme, copy a block in `public/themes.css`, give it a new `data-theme` name, and add it to the `THEMES` list in `public/app.js`.

## WhatsApp suggestions button
Set the env var `WHATSAPP_NUMBER` on Vercel (country code + number, e.g. `919876543210`) and redeploy. A "Suggest a feature" button appears in the sidebar and in Settings; it opens WhatsApp with a pre-filled message to you. If the variable is not set, the button is hidden.

## Extra foods and exercises (release 4)
`seed_extra.py` holds ~260 more foods (South/North Indian, street food, regional, sweets, British, gym foods, drinks) and ~120 more exercises. They are added once at startup by name and never overwrite anything. Values are approximate per the stated serving.

## Release 5 settings (all optional Vercel environment variables)
| Variable | What it switches on |
|---|---|
| `GOOGLE_CLIENT_ID` | The "Continue with Google" button on the log-in / create-account screen. See "Google sign-in" above. Until it is set, only email + password shows. |
| `WHATSAPP_NUMBER` | "Suggest a feature" WhatsApp button (country code + number, e.g. `919876543210`). |
| `ANTHROPIC_API_KEY` | "Estimate from a photo" in Nutrition. Each estimate is a paid API call (about 15 per user per day are allowed). Optional `ANTHROPIC_MODEL` to change the model. |
| `YOUTUBE_API_KEY` | More reliable demo-video lookup for custom exercises. Without it, the first result of YouTube's public search is used. |

After adding or changing a variable in Vercel: Deployments → the latest one → Redeploy.

### Google sign-in, step by step
1. Go to https://console.cloud.google.com → create a project (any name).
2. APIs & Services → OAuth consent screen → External → fill the app name and your email → Save. Add yourself as a test user, then "Publish app" when ready for everyone.
3. APIs & Services → Credentials → Create credentials → OAuth client ID → Web application.
4. Under "Authorised JavaScript origins" add `https://fitpulse101.vercel.app` (and your own domain if you add one). No redirect URI is needed.
5. Copy the Client ID (ends in `.apps.googleusercontent.com`) into Vercel as `GOOGLE_CLIENT_ID`, then redeploy.

### What's new in release 5
- "Menon's split" appears under Routines → Start from a split, so the three default routines can be added back after deleting them.
- Dashboard: checklist (water, creatine, caffeine) sits beside Calories today; the big-3 card is underneath.
- Phone layout: set entry uses a spacious grid; chips and lists no longer squash text into one letter per line.
- Sign-up asks only for email + password (or Google). A first-run guide collects goals, water, creatine and caffeine; it can be reopened in Settings.
- Custom exercises get a YouTube demo automatically (and older ones are back-filled the next time the library loads).
- Photo calorie estimates (needs `ANTHROPIC_API_KEY`).

### Free photo estimates with Google Gemini (no payment needed)
1. Open https://aistudio.google.com/apikey and sign in with a Google account.
2. Create an API key (the free tier needs no card).
3. In Vercel add `GEMINI_API_KEY` = that key, then redeploy. "Estimate from a photo" now uses Gemini Flash.
Optional `GEMINI_MODEL` (default `gemini-flash-latest`). If both `GEMINI_API_KEY` and `ANTHROPIC_API_KEY` are set, Gemini is used.
Notes: Google's free tier has daily request limits shared by all your users, and Google may use free-tier inputs to improve its products, so the photo estimate is best treated as optional.

### Exercise demo videos
`seed_extra.py` maps ~90 of the newer exercises to YouTube videos. Any exercise still without one is looked up by the server (a few at a time, when someone opens the exercise library) and saved for everybody. No API key is needed.
