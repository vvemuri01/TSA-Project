import re
import sqlite3
from flask import Flask, request, redirect
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="site", static_url_path="")

# Create the accounts table the first time (no duplicate Gmails or usernames)
with sqlite3.connect("accounts.db") as db:
    db.execute("""CREATE TABLE IF NOT EXISTS users (
        email TEXT PRIMARY KEY, first TEXT, last TEXT, age INTEGER, password TEXT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE)""")

@app.route("/")
def start():
    return redirect("/login.html")

# Save a new account
@app.post("/register")
def register():
    form = request.form
    if form["password"] != form["confirm"]:
        return 'Passwords do not match. <a href="/register.html">Try again</a>'
    # Check the Gmail format on the server too
    if not re.fullmatch(r"[a-z0-9.]{6,30}@gmail\.com", form["email"].lower()):
        return 'Enter a valid Gmail address. <a href="/register.html">Try again</a>'
    try:
        with sqlite3.connect("accounts.db") as db:
            db.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
                       (form["email"].lower(), form["first"], form["last"], form["age"],
                        generate_password_hash(form["password"]), form["username"].strip()))
    except sqlite3.IntegrityError:
        return 'That Gmail or username is already taken. <a href="/register.html">Try again</a>'
    return redirect("/login.html")

# Check the Gmail and password
@app.post("/login")
def login():
    email = request.form["email"].lower()
    with sqlite3.connect("accounts.db") as db:
        row = db.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
    if row is None or not check_password_hash(row[0], request.form["password"]):
        return 'Wrong Gmail or password. <a href="/login.html">Try again</a>'
    return redirect("/index.html")

app.run()