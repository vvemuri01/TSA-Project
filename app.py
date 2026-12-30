import re
import sqlite3
from flask import Flask, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="site", static_url_path="")

# Lets the server remember who is signed in
app.secret_key = "change-this-to-any-long-random-text"

# Create the accounts table the first time (no duplicate emails or usernames)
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
    # Check the email looks like name@something.com
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", form["email"].lower()):
        return 'Enter a valid email address. <a href="/register.html">Try again</a>'
    # Check password strength on the server too
    if not re.fullmatch(r"(?=.*[A-Z])(?=.*[^A-Za-z0-9\s]).{7,}", form["password"]):
        return 'Password is too weak. <a href="/register.html">Try again</a>'
    try:
        with sqlite3.connect("accounts.db") as db:
            db.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
                       (form["email"].lower(), form["first"], form["last"], form["age"],
                        generate_password_hash(form["password"]), form["username"].strip()))
    except sqlite3.IntegrityError:
        return 'That email or username is already taken. <a href="/register.html">Try again</a>'
    return redirect("/login.html")

# Check the email and password, then remember the user
@app.post("/login")
def login():
    email = request.form["email"].lower()
    with sqlite3.connect("accounts.db") as db:
        row = db.execute("SELECT password, username FROM users WHERE email = ?", (email,)).fetchone()
    if row is None or not check_password_hash(row[0], request.form["password"]):
        return 'Wrong email or password. <a href="/login.html">Try again</a>', 401
    session["username"] = row[1]
    return redirect("/index.html")

# Tells a page who is signed in
@app.route("/me")
def me():
    return {"username": session.get("username")}

# Signs out and reports which account it was
@app.post("/logout")
def logout():
    return {"username": session.pop("username", None)}

app.run()