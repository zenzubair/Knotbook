import re
from functools import wraps
from flask import session, redirect, url_for

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "email" not in session:
            return redirect(url_for("auth.staff_login"))
        return f(*args, **kwargs)
    return decorated_function


# Role based access control decorator
def role_required(*roles):
    def wrapper(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "role" not in session or session["role"] not in roles:
                return redirect(url_for("auth.staff_login"))
            return f(*args, **kwargs)
        return decorated_function
    return wrapper

# -------------table colors ------------
table_raw_colors = [
    "table-default",
    "table-primary",
    "table-secondary",
    "table-success",
    "table-danger",
    "table-warning",
    "table-info",
]

# -------------table colors ------------

def is_valid_username(username):
    """Allows letters, numbers, underscores, dots, and spaces (3–50 chars)."""
    if username is None or username.strip() == "" or username == "None":
        return False
    pattern = r'^[A-Za-z0-9_.\s]{3,50}$'
    return re.match(pattern, username) is not None

def is_valid_email(email):
    """Basic email regex validation"""
    if email is None or email.strip() == "" or email == "None":
        return False
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def is_valid_password(password):
    """Password: 6–20 chars, letters, numbers, allowed special chars"""
    if password is None or password.strip() == "" or password == "None":
        return False  
    pattern = r'^[A-Za-z0-9@#$%^&+=!]{6,20}$'
    return re.match(pattern, password) is not None

def is_alphanumeric_with_spaces(text):
    """Letters, numbers, and spaces"""
    pattern = r'^[A-Za-z0-9\s]+$'
    return re.match(pattern, text) is not None

def is_valid_phone(phone):
    if phone is None or phone == 'None':
        return False
    # Allows digits, optional leading +, length between 10 and 15
    pattern = r'^\+?\d{8,15}$'
    return re.match(pattern, phone) is not None

def is_valid_password(password):
    if password is None or password == 'None':
        return False
    # At least one uppercase, one lowercase, one digit, one special character, length between 8 and 20
    pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,20}$'
    return re.match(pattern, password) is not None

def is_valid_num(num):
    if num is None or num == 'None':
        return False
    # Only digits
    pattern = r'^[0-9]+$'
    return re.match(pattern, num) is not None

def is_valid_price(price):
    if price is None or price == 'None':
        return False
    # Digits with up to two decimal places
    pattern = r'^\d+(\.\d{1,2})?$'
    return re.match(pattern, price) is not None

def is_valid_long_text(text):
    if text is None or text == 'None':
        return False
    # Allows letters, numbers, spaces, and common punctuation
    pattern = r'^[a-zA-Z0-9\s:,\.\-\*\(\)\'\r\n]+$'
    return re.match(pattern, text) is not None

def is_valid_address(address):
    if address is None or address == 'None':
        return False
    # Allows letters, numbers, spaces, commas, periods, hyphens, and hash symbols
    pattern = r'^[a-zA-Z0-9\s:,\.\-\*\(\)\'#/&]+$'
    return re.match(pattern, address) is not None