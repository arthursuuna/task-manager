import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Database configuration — Railway injects DATABASE_URL automatically
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///local.db")

# SQLAlchemy requires postgresql:// not postgres://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")

db = SQLAlchemy(app)


# ── Model ──────────────────────────────────────────────────────────────────────

class Task(db.Model):
    __tablename__ = "tasks"

    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(200), nullable=False)
    description= db.Column(db.Text, default="")
    done       = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":          self.id,
            "title":       self.title,
            "description": self.description,
            "done":        self.done,
            "created_at":  self.created_at.isoformat(),
        }


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return render_template("index.html", tasks=tasks)


# CREATE
@app.route("/tasks", methods=["POST"])
def create_task():
    title       = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title:
        return redirect(url_for("index"))
    task = Task(title=title, description=description)
    db.session.add(task)
    db.session.commit()
    return redirect(url_for("index"))


# READ (single task as JSON — useful for API consumers)
@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(task.to_dict())


# UPDATE — toggle done status
@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.done = not task.done
    db.session.commit()
    return redirect(url_for("index"))


# UPDATE — edit title/description
@app.route("/tasks/<int:task_id>/edit", methods=["POST"])
def edit_task(task_id):
    task        = Task.query.get_or_404(task_id)
    task.title  = request.form.get("title", task.title).strip()
    task.description = request.form.get("description", task.description).strip()
    db.session.commit()
    return redirect(url_for("index"))


# DELETE
@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("index"))


# Health-check endpoint (useful for Railway)
@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


# ── Startup ────────────────────────────────────────────────────────────────────

def seed_data():
    """Insert sample rows if the table is empty."""
    if Task.query.count() == 0:
        samples = [
            Task(title="Deploy app on Railway",
                 description="Follow the Railway quickstart guide"),
            Task(title="Connect PostgreSQL database",
                 description="Provision via Railway dashboard and link DATABASE_URL"),
            Task(title="Set up CI/CD with GitHub",
                 description="Push to main → auto-redeploy on Railway"),
        ]
        db.session.add_all(samples)
        db.session.commit()
        print("Seeded 3 sample tasks.")


with app.app_context():
    db.create_all()
    seed_data()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
