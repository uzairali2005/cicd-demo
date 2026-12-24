from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "tasks.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def dashboard():
    search = request.args.get("search", "").strip()

    conn = get_db()

    if search:
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE title LIKE ? ORDER BY id DESC",
            (f"%{search}%",)
        ).fetchall()
    else:
        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]

    pending = total - completed

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        search=search
    )


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "Other")
    priority = request.form.get("priority", "Medium")

    if not title:
        return redirect(url_for("dashboard"))

    conn = get_db()

    conn.execute(
        "INSERT INTO tasks (title, category, priority) VALUES (?, ?, ?)",
        (title, category, priority)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/complete/<int:task_id>")
def complete_task(task_id):
    conn = get_db()

    conn.execute(
        "UPDATE tasks SET completed = 1 - completed WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/health")
def health():
    return {"status": "unhealthy"}, 503


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
