# Login / signup routes
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models.user import User
from werkzeug.security import generate_password_hash, check_password_hash
from app.utils.validators import is_valid_email, is_valid_password , is_valid_username
import time
from app import mysql

auth_rt = Blueprint("auth", __name__, url_prefix="/auth")

# --------------Sign up for normal user -----------------
@auth_rt.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")
        re_password = request.form.get("re_password")
        role = "user"
        status = "active"
        user_img_urld = "../static/front_end/img/default.png"
        # Basic validation
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        if not is_valid_username(username):
            flash("Invalid user name. use character number or spces. ","danger")
            return  redirect(url_for("auth.register"))
        
        if not is_valid_email(email):
            flash("Invalid email format.", "danger")
            return redirect(url_for("auth.register"))
        
        if re_password != password :
            flash("Password did not match.." , "danger")
            return redirect(url_for("auth.register"))
        
        # if not is_valid_password(password):
        #     flash("Password must be at least 6 characters long.", "danger")
        #     return redirect(url_for("auth.register"))

        # Check if user already exists
        existing_user = User.get_by_email(email)
        if existing_user:
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))
        
        elif existing_user['user_status'] == "not-active" :
            flash("User not active.", "danger")
            return redirect(url_for("auth.register"))
        
        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, phone=phone , password=hashed_password , role = role , status = status , user_img_urld = user_img_urld )
        new_user.save()

        flash("Account has been created successfully..! Please log in.", "success")

        return redirect(url_for("auth.login"))

    return render_template("front_end/auth/register.html")


# Login route
@auth_rt.route("/login", methods=["GET", "POST"])
def login():
    # ✅ Already logged in
    role = session.get('role')
    if role in ('admin', 'sales', 'manager'):
        return redirect(url_for("admin.dashboard"))
    elif role == 'user':
        return redirect(url_for('main.index'))
    
    elif request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        # --- Custom validation ---
        if not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.login"))
        
        elif not is_valid_email(email):
           flash("Invalid email format.", "danger")
           return redirect(url_for("auth.login"))
        
        # elif not is_valid_password(password):
        #       flash("Invalid password format.", "danger")
        #       return redirect(url_for("auth.login"))
        
        else:
            user = User.get_by_email(email)
            if not user:
                flash("Email not found. Please register first.", "danger")
                return redirect(url_for("auth.login"))
            
            if not check_password_hash(user['password'], password):  # TODO: Use hashed passwords later
                flash(f"Incorrect password. Please try again.{user}", "danger")
                return redirect(url_for("auth.login"))
                    #----- check user status------
            if user['user_status']=='not-active' :
                flash("User not active.", "danger")
                return redirect(url_for("auth.login"))
            
            else:
                if user['role'] == 'user':
                    # msg = "Login successful!"
                    # Optionally, set session here
                    session["user_id"] = user['user_id']
                    session["username"] = user['username']
                    session["email"] = user['email']
                    session["role"] = user['role']
                    session["user_img_url"] = user['user_img_url']
                    return redirect(url_for("main.index"))
                else:    
                    flash("Please login through staff link", "danger")
                    return redirect(url_for("auth.staff_login"))
            
    return render_template("front_end/auth/login.html")
# --------------end Sign up for normal user -----------------

# --------------Log in for admin / staff -----------------
@auth_rt.route("/staff/register", methods=["GET", "POST"])
def staff_register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")
        re_password = request.form.get("re_password")
        role = "sales"
        status = "not-active"
        user_img_urld = "../static/front_end/img/default.png"

        # Basic validation
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.staff_register"))

        if not is_valid_username(username):
            flash("Invalid user name. use character number or spces. ","danger")
            return  redirect(url_for("auth.staff_register"))
            
        if not is_valid_email(email):
            flash("Invalid email format.", "danger")
            return redirect(url_for("auth.staff_register"))
        
        # if not is_valid_password(password):
        #     flash("Password must be at least 6 characters long.", "danger")
        #     return redirect(url_for("auth.staff_register"))
        
        if re_password != password :
            flash("Password did not match.." , "danger")
            return redirect(url_for("auth.staff_register"))
            
        # Check if user already exists
        existing_user = User.get_by_email(email)
        if existing_user:
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.staff_register"))

        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, phone=phone , password=hashed_password , role = role , status = status , user_img_url = user_img_urld)
        new_user.save()

        flash("Account has been created successfully..! Please log in.", "success")
        return redirect(url_for("auth.staff_login"))

    return render_template("admin/auth/register.html")


# Login route
@auth_rt.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    # ✅ Already logged in
    role = session.get('role')
    if role in ('admin', 'sales', 'manager'):
        return redirect(url_for("admin.dashboard"))
    elif role == 'user':
        return redirect(url_for('main.index'))

    elif request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        # --- Basic validations ---
        if not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.staff_login"))

        if not is_valid_email(email):
            flash("Invalid email format.", "danger")
            return redirect(url_for("auth.staff_login"))

        # if not is_valid_password(password):
        #     flash("Invalid password format.", "danger")
        #     return redirect(url_for("auth.staff_login"))

        # --- Fetch user ---
        user = User.get_by_email(email)
        if not user:
            flash("Email not found. Please register first.", "danger")
            return redirect(url_for("auth.staff_login"))

        # --- Check password ---
        if not check_password_hash(user['password'], password):
            flash("Incorrect password. Please try again.", "danger")
            return redirect(url_for("auth.staff_login"))
        
        #----- check user status------
        if user['user_status']=='not-active' :
            flash(f"User not active{user}.", "danger")
            return redirect(url_for("auth.staff_login"))

        # --- Role-based login ---
        if user['role'] in ('admin', 'sales', 'manager'):
            session["user_id"] = user['user_id']
            session["email"] = user['email']
            session["username"] = user['username']
            session["role"] = user['role']
            session["user_img_url"] = user['user_img_url']
            flash(f"Welcome, {user['username']}!", "success")
            return redirect(url_for("admin.dashboard"))
        else:
            flash("Access denied. Only Admin, Sales, and Manager can log in here.", "danger")
            return redirect(url_for("auth.staff_login"))

    # GET request → render login page
    return render_template("admin/auth/login.html")

# Logout route
@auth_rt.route("/staff/logout")
def staff_logout():
    session['user_id'] = None
    session['email'] = None
    session['username'] = None
    session['role'] = None
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("auth.staff_login"))

# --------------end Log in for admin / staff -----------------

# Logout route
@auth_rt.route("/logout")
def logout():
    session['user_id'] = None
    session['email'] = None
    session['username'] = None
    session['role'] = None
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("auth.login"))
