from flask import Flask, request, redirect, session, jsonify, render_template_string
import sqlite3, os
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret")
DB = os.getenv("DB_PATH", "tasks.db")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS tasks("
                "id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "title TEXT NOT NULL, done INTEGER DEFAULT 0)")
    con.commit(); con.close()

HOME = """
<!doctype html><html><head><title>Task Manager</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="container py-4"><div style="background:{{ color }};color:white;padding:6px;text-align:center">Version: {{ color }}</div>
<h2>Task Manager v2</h2><a href="/logout">Logout</a>
<form method="post" action="/add" class="d-flex my-3">
<input name="title" class="form-control me-2" placeholder="New task" required>
<button class="btn btn-primary">Add</button></form>
<ul class="list-group">
{% for t in tasks %}
<li class="list-group-item d-flex justify-content-between">
<span>{{ '✔ ' if t.done else '' }}{{ t.title }}</span>
<span><a href="/toggle/{{t.id}}">Done</a> | <a href="/delete/{{t.id}}">Delete</a></span>
</li>{% endfor %}</ul></body></html>
"""

LOGIN = """
<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="container py-5" style="max-width:400px">
<h3> User Login</h3><p class="text-danger">{{ error }}</p>
<form method="post"><input name="username" class="form-control mb-2" placeholder="Username">
<input name="password" type="password" class="form-control mb-2" placeholder="Password">
<button class="btn btn-primary w-100">Login</button></form></body></html>
"""

def logged_in():
    return session.get("user")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["user"] = "admin"
            return redirect("/")
        return render_template_string(LOGIN, error="Invalid credentials")
    return render_template_string(LOGIN, error="")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def home():
    if not logged_in():
        return redirect("/login")
    con = db()
    tasks = con.execute("SELECT * FROM tasks").fetchall()
    con.close()
    return render_template_string(HOME, tasks=tasks, color=os.getenv("APP_COLOR","blue"))

@app.route("/add", methods=["POST"])
def add():
    if not logged_in():
        return redirect("/login")
    con = db()
    con.execute("INSERT INTO tasks(title) VALUES(?)", (request.form["title"],))
    con.commit(); con.close()
    return redirect("/")

@app.route("/toggle/<int:tid>")
def toggle(tid):
    if not logged_in():
        return redirect("/login")
    con = db()
    con.execute("UPDATE tasks SET done = 1 - done WHERE id=?", (tid,))
    con.commit(); con.close()
    return redirect("/")

@app.route("/delete/<int:tid>")
def delete(tid):
    if not logged_in():
        return redirect("/login")
    con = db()
    con.execute("DELETE FROM tasks WHERE id=?", (tid,))
    con.commit(); con.close()
    return redirect("/")

# ---------- REST API ----------
@app.route("/api/tasks", methods=["GET"])
def api_list():
    con = db()
    rows = [dict(r) for r in con.execute("SELECT * FROM tasks")]
    con.close()
    return jsonify(rows)

@app.route("/api/tasks", methods=["POST"])
def api_create():
    data = request.get_json(silent=True)
    if not data or not data.get("title"):
        return jsonify(error="title is required"), 400
    con = db()
    cur = con.execute("INSERT INTO tasks(title) VALUES(?)", (data["title"],))
    con.commit(); new_id = cur.lastrowid; con.close()
    return jsonify(id=new_id, title=data["title"]), 201

@app.route("/api/tasks/<int:tid>", methods=["PUT"])
def api_update(tid):
    data = request.get_json(silent=True) or {}
    con = db()
    con.execute("UPDATE tasks SET title=COALESCE(?,title), done=COALESCE(?,done) WHERE id=?",
                (data.get("title"), data.get("done"), tid))
    con.commit(); con.close()
    return jsonify(message="updated")

@app.route("/api/tasks/<int:tid>", methods=["DELETE"])
def api_delete(tid):
    con = db()
    con.execute("DELETE FROM tasks WHERE id=?", (tid,))
    con.commit(); con.close()
    return jsonify(message="deleted")

@app.route("/health")
def health():
    return jsonify(status="ok")

@app.errorhandler(404)
def not_found(e):
    return jsonify(error="Not found"), 404

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)