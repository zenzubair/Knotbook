from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models.event import Event
from app.models.user import User
from app.models.booking import Booking
from app.models.category import Category
from app.models.message import Message
from app.utils.validators import login_required, role_required
from functools import wraps
from app import mysql

admin_rt = Blueprint("admin", __name__, url_prefix="/admin")

# Admin dashboard
@admin_rt.route("/")
@login_required
@role_required("admin", "sales", "manager")
def dashboard():
    users_count = User.user_count()
    events_count = Event.event_count()
    bookings_count = Booking.booking_count()
    messages_count = Message.message_count()
    category_count = Category.category_count()

    all_user_details = User.all_users(offset=0, per_page=8)
    all_bookings = Booking.get_all(offset=0, per_page=12)
    return render_template("admin/index.html", users_count=users_count, events_count=events_count, bookings_count=bookings_count, messages_count=messages_count, category_count=category_count, all_user_details=all_user_details , all_bookings=all_bookings)

# Manage events
@admin_rt.route("/events")
@login_required
@role_required("admin", "sales", "manager")
def manage_events():

    events = Event.get_all()
    return render_template("admin/manage_events.html", events=events)


