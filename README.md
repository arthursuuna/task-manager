# Task Manager — Railway PaaS Demo

A simple Flask task manager with PostgreSQL, deployed on Railway.  
Built for the PaaS Practical Assignment.

## Tech stack

| Layer      | Technology              |
|------------|-------------------------|
| Backend    | Python 3.11 + Flask 3   |
| Database   | PostgreSQL (Railway)    |
| ORM        | Flask-SQLAlchemy        |
| Server     | Gunicorn                |
| Platform   | Railway (PaaS)          |
| CI/CD      | GitHub → Railway        |

## CRUD operations

| Operation | Route                          | Method |
|-----------|-------------------------------|--------|
| Create    | `/tasks`                       | POST   |
| Read all  | `/`                            | GET    |
| Read one  | `/tasks/<id>`                  | GET    |
| Update    | `/tasks/<id>/toggle` or `/edit`| POST   |
| Delete    | `/tasks/<id>/delete`           | POST   |

---

## Local development

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/railway-task-app.git
cd railway-task-app

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and set SECRET_KEY

# 5. Run the app (uses SQLite locally)
python app.py
# Visit http://localhost:5000
```

---

## Deploying to Railway

### Step 1 — Create Railway account
Go to [railway.app](https://railway.app) and sign up (free tier available).

### Step 2 — Push code to GitHub
```bash
git init
git add .
git commit -m "Initial commit: Flask task manager"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/railway-task-app.git
git push -u origin main
```

### Step 3 — Create a new Railway project
1. Go to [railway.app/dashboard](https://railway.app/dashboard)
2. Click **New Project** → **Deploy from GitHub repo**
3. Select your `railway-task-app` repository
4. Railway auto-detects Python and runs Nixpacks build

### Step 4 — Provision PostgreSQL
1. In your Railway project dashboard, click **+ New**
2. Select **Database** → **Add PostgreSQL**
3. Railway creates the database and sets `DATABASE_URL` automatically

### Step 5 — Add environment variables
In the Railway service settings → **Variables**, add:
```
SECRET_KEY = your-long-random-secret-key-here
```
`DATABASE_URL` is injected automatically by Railway's PostgreSQL plugin.

### Step 6 — Deploy
Railway deploys automatically on every push to `main`.  
Your app URL appears in the Railway dashboard (e.g. `https://railway-task-app-production.up.railway.app`).

---

## Environment variables reference

| Variable       | Required | Description                        |
|----------------|----------|------------------------------------|
| `DATABASE_URL` | Yes      | Auto-set by Railway PostgreSQL     |
| `SECRET_KEY`   | Yes      | Flask session secret (set manually)|
| `PORT`         | No       | Auto-set by Railway (default 5000) |

---

## Database schema

```sql
CREATE TABLE tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    done        BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMP DEFAULT NOW()
);
```

---

## CI/CD workflow

Every `git push` to the `main` branch triggers:
1. Railway detects the new commit via GitHub webhook
2. Nixpacks builds the Python environment
3. `pip install -r requirements.txt` runs
4. Gunicorn starts on the assigned `$PORT`
5. Health check at `/health` confirms the deploy succeeded

---

## Health check

```
GET /health
→ {"status": "ok", "timestamp": "2026-04-03T10:00:00"}
```
