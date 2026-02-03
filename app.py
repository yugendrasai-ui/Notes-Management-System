from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import mysql.connector
import uuid



app = Flask(__name__)


#mail configuration
app.secret_key = "secret123"
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'yugendrasai797@gmail.com'
app.config['MAIL_PASSWORD'] = 'kycuarxxbkgwfvqd'  # no spaces
app.config['MAIL_DEFAULT_SENDER'] = 'yugendrasai797@gmail.com'
mail = Mail(app)


# database configuration
app.secret_key = "secret123"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="college"
)
cursor = db.cursor(dictionary=True)

# ---------- REGISTER ----------
@app.route("/", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        cursor.execute(
            "INSERT INTO user1 (username,email,password) VALUES (%s,%s,%s)",
            (username, email, password)
        )
        db.commit()
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor.execute("SELECT * FROM user1 WHERE username=%s", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

    return render_template("login.html")

# ---------- FORGOT PASSWORD ----------
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]

        token = str(uuid.uuid4())
        expiry = datetime.now() + timedelta(minutes=15)

        cursor.execute(
            "UPDATE user1 SET reset_token=%s, token_expiry=%s WHERE email=%s",
            (token, expiry, email)
        )
        db.commit()

        reset_link = f"http://127.0.0.1:5000/reset-password/{token}"

        msg = Message(
            subject="Reset Your Password",
            recipients=[email]
        )
        msg.body = f"""
Hello,

Click the link below to reset your password:

{reset_link}

This link is valid for 15 minutes.
If you did not request this, ignore this email.
"""
        mail.send(msg)

        flash("Password reset link sent to your email.")
        return redirect(url_for("login"))

    return render_template("forgot_password.html")



# ---------- RESET PASSWORD ----------
@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    cursor.execute(
        "SELECT * FROM user1 WHERE reset_token=%s AND token_expiry > NOW()",
        (token,)
    )
    user = cursor.fetchone()

    if not user:
        return "Invalid or expired reset link"

    if request.method == "POST":
        new_password = generate_password_hash(request.form["password"])

        cursor.execute(
            "UPDATE user1 SET password=%s, reset_token=NULL, token_expiry=NULL WHERE id=%s",
            (new_password, user["id"])
        )
        db.commit()

        flash("Password updated successfully.")
        return redirect(url_for("login"))

    return render_template("reset_password.html")



# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    cursor.execute(
        "SELECT * FROM notes WHERE user_id=%s",
        (session["user_id"],)
    )
    notes = cursor.fetchall()
    return render_template("dashboard.html", notes=notes)

# ---------- ADD NOTE ----------
@app.route("/addnote", methods=["POST"])
def addnote():
    title = request.form["title"]
    content = request.form["content"]

    cursor.execute(
        "INSERT INTO notes (title,content,user_id) VALUES (%s,%s,%s)",
        (title, content, session["user_id"])
    )
    db.commit()
    return redirect(url_for("dashboard"))

# ---------- VIEW NOTE ----------
@app.route("/view/<int:id>")
def view(id):
    cursor.execute(
        "SELECT * FROM notes WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )
    note = cursor.fetchone()
    return render_template("view.html", note=note)

# ---------- EDIT NOTE ----------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    cursor.execute(
        "SELECT * FROM notes WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )
    note = cursor.fetchone()

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        cursor.execute(
            "UPDATE notes SET title=%s, content=%s WHERE id=%s AND user_id=%s",
            (title, content, id, session["user_id"])
        )
        db.commit()
        return redirect(url_for("view", id=id))

    return render_template("edit.html", note=note)

# ---------- DELETE NOTE ----------
@app.route("/delete/<int:id>")
def delete(id):
    cursor.execute(
        "DELETE FROM notes WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )
    db.commit()
    return redirect(url_for("dashboard"))

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- STATIC ----------
@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)
