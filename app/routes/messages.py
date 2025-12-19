# users listing details and management routes
import os
from flask import Blueprint, current_app
from flask import Blueprint, render_template ,request , flash ,redirect , url_for ,session
from app.utils.validators import table_raw_colors, is_valid_username , is_valid_long_text ,is_valid_password ,is_valid_address , is_valid_email , is_valid_phone , login_required , role_required
from app.models.message import Message
from app import mysql
import math
from werkzeug.utils import secure_filename

messages_rt = Blueprint("messages", __name__, url_prefix="/messages")

#send message route can be added here if needed
@messages_rt.route("/contact", methods=["GET", "POST"])
def contact():
    send_message = None  # avoid GET error

    if request.method == "POST":
        username = request.form.get("user_name")
        email = request.form.get("email")
        subject = request.form.get("subject")
        message = request.form.get("message")

        if not is_valid_username(username):
            flash("Invalid name.", "danger")
            return redirect(url_for("messages.contact"))

        if not is_valid_email(email):
            flash("Invalid email address.", "danger")
            return redirect(url_for("messages.contact"))

        if not is_valid_long_text(subject):
            flash("Invalid subject.", "danger")
            return redirect(url_for("messages.contact"))

        if not is_valid_long_text(message):
            flash("Invalid message.", "danger")
            return redirect(url_for("messages.contact"))

        send_message = Message.send_message(username, email, subject, message)

        if send_message:
            flash("Thank you for contacting us!", "success")
        else:
            flash("Failed to send message. Please try again later.", "danger")

        return redirect(url_for("messages.contact"))

    return render_template("front_end/contact.html", send_message=send_message)

# View all messages
@messages_rt.route("/all_messages", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager", "sales")
def all_messages():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    messages = Message.get_all_messages( offset=offset, per_page=per_page)
    total_messages = Message.message_count()  # <-- add this method
    total_pages = math.ceil(total_messages / per_page)
    return render_template("admin/all_messeges.html", messages=messages, page=page , total_pages = total_pages , table_raw_colors=table_raw_colors)

@messages_rt.route("/view_message", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager", "sales")
def view_message():
    message_id = request.args.get("message_id") or request.form.get("message_id")
    message = Message.get_message_by_id(message_id)

    if not message:
        flash("Message not found.", "danger")
        return redirect(url_for("messages.all_messages"))

    if request.method == "POST":
        # Handle any form submissions here if needed
        pass

    return render_template("admin/view_message.html", message=message)

@messages_rt.route("/update_message", methods=["GET", "POST"])
@login_required
@role_required("admin", "manager")
def update_message():
    message_id = request.form.get("message_id") or request.args.get("message_id")
    if not message_id:
        flash("Message ID is required.", "danger")
        return redirect(url_for("messages.all_messages"))
    
    # Fetch message details
    message = Message.get_message_by_id(message_id)
    if not message:
        flash("Message not found.", "danger")
        return redirect(url_for("messages.all_messages"))
    
    # 🟢 Handle GET (show form)
    if request.method == "GET":
        return render_template("admin/update_message.html", message=message)
    
    # 🟠 Handle POST (update form submission)
    if request.method == "POST":
        subject = request.form.get("subject")
        status = request.form.get("status")
        message = request.form.get("message")

        # Input validation
        
        if not is_valid_long_text(subject):
            flash("Invalid subject format.", "danger")
            return redirect(url_for("messages.update_message", message_id=message_id))
        if not is_valid_username(status):
            flash("Invalid status format.", "danger")
            return redirect(url_for("messages.update_message", message_id=message_id))
        
        if not is_valid_long_text(message):
            flash("Invalid message content format.", "danger")
            return redirect(url_for("messages.update_message", message_id=message_id))

        # Update message in the database
        success = Message.update_message(message_id, subject, status, message)
        if not success:
            flash("Failed to update message.", "danger")
        else:
            flash("Message updated successfully.", "success")

    # ✅ Redirect properly after POST
    return redirect(url_for("messages.all_messages"))

@messages_rt.route("/delete_message", methods=["POST"])
@login_required
@role_required("admin")
def delete_message():
    message_id = request.form.get("message_id")
    if not message_id:
        flash("Message ID is required.", "danger")
        return redirect(url_for("messages.all_messages"))
    
    # Fetch message details
    message = Message.get_message_by_id(message_id)
    if not message:
        flash("Message not found.", "danger")
        return redirect(url_for("messages.all_messages"))
    
    # Delete message
    success = Message.delete_message(message_id)
    if not success:
        flash("Failed to delete message.", "danger")
    else:
        flash("Message deleted successfully.", "success")

    return redirect(url_for("messages.all_messages"))

