from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from . import storage

bp = Blueprint("users", __name__)


@bp.route("/")
def index():
    return redirect(url_for("users.list_users"))


@bp.route("/users")
def list_users():
    data_file = current_app.config["DATA_FILE"]
    users = storage.get_all_users(data_file)
    return render_template("users/list.html", users=users)


@bp.route("/users/add", methods=["GET", "POST"])
def add_user():
    if request.method == "POST":
        data_file = current_app.config["DATA_FILE"]
        user_data = {
            "username": request.form["username"],
            "first_name": request.form["first_name"],
            "last_name": request.form["last_name"],
            "email": request.form["email"],
            "location": request.form.get("location", ""),
            "department": request.form.get("department", ""),
        }
        storage.add_user(data_file, user_data)
        flash("User added successfully.")
        return redirect(url_for("users.list_users"))
    return render_template("users/add.html")


@bp.route("/users/<user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id):
    data_file = current_app.config["DATA_FILE"]
    if request.method == "POST":
        user_data = {
            "username": request.form["username"],
            "first_name": request.form["first_name"],
            "last_name": request.form["last_name"],
            "email": request.form["email"],
            "location": request.form.get("location", ""),
            "department": request.form.get("department", ""),
        }
        result = storage.update_user(data_file, user_id, user_data)
        if result is None:
            flash("User not found.")
            return redirect(url_for("users.list_users"))
        flash("User updated successfully.")
        return redirect(url_for("users.list_users"))
    user = storage.get_user(data_file, user_id)
    if user is None:
        flash("User not found.")
        return redirect(url_for("users.list_users"))
    return render_template("users/edit.html", user=user)


@bp.route("/users/<user_id>/delete", methods=["POST"])
def delete_user(user_id):
    data_file = current_app.config["DATA_FILE"]
    result = storage.delete_user(data_file, user_id)
    if result:
        flash("User deleted successfully.")
    else:
        flash("User not found.")
    return redirect(url_for("users.list_users"))
