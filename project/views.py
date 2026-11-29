from flask import Blueprint, render_template, redirect, url_for, flash, session

from project import models
from project.forms import LoginForm

main = Blueprint('main', __name__)

# Landing page
@main.route('/')
def index():
    return render_template("index.html")

# Login page
@main.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = models.check_login(form.email.data, form.password.data)

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("main.index"))

        flash("Invalid email address or password", "danger")

    return render_template("login.html", form=form)

# Logout
@main.route('/logout', methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("main.index"))