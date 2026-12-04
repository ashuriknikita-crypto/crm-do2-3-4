from flask import Blueprint, render_template, session, redirect, url_for

web_bp = Blueprint("web", __name__)


@web_bp.route("/login")
def login_page():
    return render_template("login.html")


@web_bp.route("/register")
def register_page():
    return render_template("register.html")


@web_bp.route("/logout", methods=["POST"])
def logout_page():
    session.pop("user_id", None)
    return redirect(url_for("index"))


@web_bp.route("/er")
def er_page():
    return render_template("er.html")
