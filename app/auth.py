from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from . import db
from .models import User


auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@auth_bp.post("/login")
def login_post():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        flash("Invalid username or password", "danger")
        return redirect(url_for("auth.login"))

    login_user(user)
    return redirect(url_for("main.dashboard"))


@auth_bp.get("/register")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@auth_bp.post("/register")
def register_post():
    username = (request.form.get("username") or "").strip()
    email = (request.form.get("email") or "").strip() or None
    password = request.form.get("password") or ""
    role = (request.form.get("role") or "analyst").strip().lower()

    if role not in {"admin", "analyst"}:
        role = "analyst"

    if not username or not password:
        flash("Username and password are required", "danger")
        return redirect(url_for("auth.register"))

    if User.query.count() == 0:
        role = "admin"  # first user becomes admin

    if User.query.filter_by(username=username).first() is not None:
        flash("Username already exists", "danger")
        return redirect(url_for("auth.register"))

    if email and User.query.filter_by(email=email).first() is not None:
        flash("Email already exists", "danger")
        return redirect(url_for("auth.register"))

    user = User()
    user.username = username
    user.email = email
    user.role = role
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    flash("Registration successful. Please log in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.get("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
