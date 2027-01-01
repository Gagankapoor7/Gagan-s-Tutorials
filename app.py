"""Gagan's Tutorials: a small video tutorial library."""
import os
import sqlite3
from pathlib import Path

from flask import Flask, abort, g, jsonify, render_template, request

BASE = Path(__file__).parent
DB_PATH = os.environ.get("DB_PATH", BASE / "tutorials.db")

app = Flask(__name__)

# title, category, description, file name, poster colour
SAMPLES = [
    ("Linux File Permissions", "Linux", "What rwx means and how chmod changes it.", "linux-permissions", "0x1f7a5c"),
    ("Users and Groups", "Linux", "Create users and give them only what they need.", "linux-users", "0x2a6f97"),
    ("What Is a VPC?", "AWS", "Your own private network inside AWS.", "aws-vpc", "0x1d4e89"),
    ("Public vs Private Subnets", "AWS", "The route table decides which is which.", "aws-subnets", "0x5a4fcf"),
    ("Your First Pipeline", "DevOps", "Push code and let GitHub Actions do the rest.", "devops-pipeline", "0x5b3fa0"),
    ("Terraform Basics", "DevOps", "Describe servers in code, then build them.", "devops-terraform", "0x3f5d7d"),
]


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    connection = g.pop("db", None)
    if connection:
        connection.close()


def init_db():
    """Create the table and add sample rows. Safe to run more than once."""
    connection = sqlite3.connect(DB_PATH)
    with connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS videos (
                   slug TEXT PRIMARY KEY,
                   title TEXT NOT NULL,
                   category TEXT NOT NULL,
                   description TEXT NOT NULL
               )"""
        )
        connection.executemany(
            "INSERT OR IGNORE INTO videos (slug, title, category, description) VALUES (?, ?, ?, ?)",
            [(slug, title, cat, desc) for title, cat, desc, slug, _ in SAMPLES],
        )
    connection.close()


@app.route("/")
def home():
    search = request.args.get("q", "").strip()
    like = f"%{search}%"
    # The ? placeholders keep user input out of the SQL itself (no SQL injection).
    rows = db().execute(
        "SELECT * FROM videos WHERE title LIKE ? OR category LIKE ? ORDER BY category, title",
        (like, like),
    ).fetchall()
    rows_by_category = {}
    for row in rows:
        rows_by_category.setdefault(row["category"], []).append(row)
    return render_template("home.html", categories=rows_by_category, search=search)


@app.route("/watch/<slug>")
def watch(slug):
    video = db().execute("SELECT * FROM videos WHERE slug = ?", (slug,)).fetchone()
    if video is None:
        abort(404)
    more = db().execute(
        "SELECT * FROM videos WHERE slug != ? ORDER BY category = ? DESC, title LIMIT 3",
        (slug, video["category"]),
    ).fetchall()
    return render_template("watch.html", video=video, more=more)


@app.route("/health")
def health():
    """The load balancer will call this later. It fails if the database is down."""
    db().execute("SELECT 1 FROM videos LIMIT 1")
    return jsonify(status="ok")


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
