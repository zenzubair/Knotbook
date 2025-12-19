# users listing details and management routes
import os
from flask import Blueprint, current_app
from flask import Blueprint, render_template ,request , flash ,redirect , url_for ,session
from app.utils.validators import table_raw_colors, is_valid_username , is_valid_long_text ,is_valid_password ,is_valid_address , is_valid_email , is_valid_phone , login_required , role_required
from app.models.user import User
from app import mysql
import math
from werkzeug.utils import secure_filename

users_rt = Blueprint("users", __name__, url_prefix="/users")

# Allowed extensions
ALLOWED_FILE_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

# File extension validation
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_FILE_EXTENSIONS
    )

@users_rt.route("/all_users")
@login_required
@role_required("admin", "manager", "sales")
def all_users():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    all_users = User.all_users(offset=offset, per_page=per_page)
    total_users = User.user_count()  # <-- add this method
    total_pages = math.ceil(total_users / per_page)

    return render_template(
        "admin/all_users.html",
        all_users=all_users,
        page=page,
        total_pages=total_pages,
        table_raw_colors=table_raw_colors
    )

@users_rt.route("/view_user", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager", "sales")
def view_user():
    user_id = request.args.get("user_id") or request.form.get("user_id")
    user = User.get_by_id(user_id)

    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("users.all_users"))

    if request.method == "POST":
        # Handle any form submissions here if needed
        pass

    return render_template("admin/view_user.html", user=user)

@users_rt.route("/update_user", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager")
def update_user():
    user_id = request.form.get("user_id") or request.args.get("user_id")
    if not user_id:
        flash("User ID is required.", "danger")
        return redirect(url_for("users.all_users"))
    
    # Fetch user details
    user = User.get_by_id(user_id)
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("users.all_users"))
    
    # 🟢 Handle GET (show form)
    if request.method == "GET":
        return render_template("admin/update_user.html", user=user)
    
    # 🟠 Handle POST (update form submission)
    if request.method == "POST":
        role = request.form.get("role")
        user_status = request.form.get("user_status")

        # Input validation
        if not is_valid_username(role):
            flash("Invalid role format.", "danger")
            return redirect(url_for("users.update_user", user_id=user_id))

        if not is_valid_address(user_status):
            flash("Invalid user status format.", "danger")
            return redirect(url_for("users.update_user", user_id=user_id))

        # Update user in the database
        success = User.update_user(user_id, role, user_status)
        if not success:
            flash("Failed to update user.", "danger")
        else:
            flash("User updated successfully.", "success")

    # ✅ Redirect properly after POST
    return redirect(url_for("users.all_users"))

@users_rt.route("/profile_update", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager", "sales", "user")
def profile_update():
    # 1. Read user_id from GET or POST
    user_id = request.form.get("user_id") or request.args.get("user_id")

    if not user_id:
        flash("User ID is required.", "danger")
        return redirect(url_for("users.all_users"))

    # 2. Prevent users from editing other users' profiles
    if str(user_id) != str(session.get("user_id")):
        flash("Unauthorized access.", "danger")
        return redirect(url_for("users.all_users"))

    # 3. Fetch user details for GET request
    user = User.get_by_id(user_id)
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("users.all_users"))

    # -----------------------------
    # 4. IF GET → show profile page
    # -----------------------------
    if request.method == "GET":
        return render_template("admin/profile_update.html", user=user)

    # -----------------------------
    # 5. IF POST → process update
    # -----------------------------
    username = request.form.get("username")
    phone = request.form.get("phone")
    password = request.form.get("password")
    re_password = request.form.get("re_password")

    # ✅ Handle file upload (only once)
    image_file = request.files.get("image")
    if image_file and allowed_file(image_file.filename):
        ext = image_file.filename.rsplit(".", 1)[1].lower()
        filename = f"user_{user_id}.{ext}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER_USER"], filename)
        image_file.save(save_path)
        img_url = f"../static/front_end/img/{filename}"
    else:
        # Keep existing image if no new one uploaded
        img_url = user.get("img_url", "../static/front_end/img/user.jpg")

    # Validate input
    if not is_valid_username(username):
        flash("Invalid user name.", "danger")
        return redirect(url_for("users.profile_update", user_id=user_id))

    # user = current user record fetched by user_id
    new_email = request.form.get("email")
    old_email = user['email']   # or user.email depending on your model

    if not is_valid_email(new_email):
        flash("Invalid email format.", "danger")
        return redirect(url_for("users.profile_update", user_id=user_id))
    # If email is changed
    if new_email != old_email:
        # Check if someone else already has this email
        existing_email = User.get_by_email(new_email)

        if existing_email:
            flash("Email already registered with another account.", "danger")
            return redirect(url_for("users.profile_update", user_id=user_id))
        
    if not is_valid_phone(phone):
        flash("Invalid phone number.", "danger")
        return redirect(url_for("users.profile_update", user_id=user_id))

    # Password optional — only validate if filled
    if password:
        if password != re_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("users.profile_update", user_id=user_id))

        if not is_valid_password(password):
            flash("Invalid password format.", "danger")
            return redirect(url_for("users.profile_update", user_id=user_id))
    else:
        # KEEP OLD PASSWORD
        password = user['password']

    # Update user
    success = User.profile_update(user_id, username, new_email, phone, password , img_url)

    if not success:
        flash("Failed to update profile.", "danger")
    else:
        flash("Profile updated successfully.", "success")

    return redirect(url_for("users.all_users"))

@users_rt.route("/delete_user", methods=["POST"])
@login_required
@role_required("admin")
def delete_user():
    user_id = request.form.get("user_id")
    if not user_id:
        flash("User ID is required.", "danger")
        return redirect(url_for("users.all_users"))
    
    # Fetch user details
    user = User.get_by_id(user_id)
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("users.all_users"))
    
    # Delete user
    success = User.delete_user(user_id)
    if not success:
        flash("Failed to delete user.", "danger")
    else:
        flash("User deleted successfully.", "success")

    return redirect(url_for("users.all_users"))

