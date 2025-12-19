#  Booking or cancellation events routes
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.booking import Booking
from app.models.event import Event
import traceback
from app.utils.validators import table_raw_colors, is_valid_username , is_valid_long_text ,is_valid_password ,is_valid_address , is_valid_email , is_valid_phone
from app import mysql
import math

bookings_rt = Blueprint("bookings", __name__, url_prefix="/bookings")

# User bookings
@bookings_rt.route("/")
def my_bookings():
    if "user_id" not in session:
        flash("Please login first.", "danger")
        return redirect(url_for("auth.login"))

    user_id = session.get("user_id")  # <-- move after login check

    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    try:
        all_bookings = Booking.get_by_user(user_id=user_id, offset=offset, per_page=per_page)
        total_bookings = Booking.booking_count_by_user(user_id=user_id)  # Count only this user's bookings
        total_pages = math.ceil(total_bookings / per_page)
    except Exception as e:
        print("ERROR:", e)
        traceback.print_exc()
        flash("Something went wrong while loading your bookings.", "danger")
        return redirect(url_for("bookings.my_bookings"))  # something safe

    return render_template(
        "front_end/bookings/my_bookings.html",
        all_bookings=all_bookings,
        total_pages=total_pages,
        page=page,
        table_raw_colors=table_raw_colors
    )

@bookings_rt.route("/my_booking_view")
def my_booking_view():
    booking_id = request.args.get("booking_id")
    booking_detail = Booking.get_by_id(booking_id)

    if not booking_detail:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings.my_bookings"))

    return render_template("front_end/bookings/my_booking_view.html", booking_detail=booking_detail)
                   


# Book an event
@bookings_rt.route("/book/<int:event_id>", methods=["POST"])
def book_event(event_id):
    if "user_id" not in session:
        flash("Please login first.", "danger")
        return redirect(url_for("auth.login"))

    booking = Booking(user_id=session["user_id"], event_id=event_id)
    booking.save()
    flash("Event booked successfully!", "success")
    return redirect(url_for("bookings.my_bookings"))

@bookings_rt.route("/cancel_booking", methods=["POST"])
def cancel_booking():
    booking_id = request.form.get("booking_id") or request.args.get("booking_id")
    if "user_id" not in session:
        flash("Please login first.", "danger")
        return redirect(url_for("auth.login"))

    booking = Booking.get_by_id(booking_id)

    if booking:
        Booking.cancel_booking(booking_id)
        flash("Booking cancelled successfully!", "success")
    else:
        flash("Booking not found or unauthorized action.", "danger")

    return redirect(url_for("bookings.my_bookings"))

@bookings_rt.route("/all_bookings")
def all_bookings():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    all_bookings = Booking.get_all(offset=offset, per_page=per_page)
    total_bookings = Booking.booking_count()  # <-- add this method
    total_pages = math.ceil(total_bookings / per_page)

    return render_template(
        "admin/all_bookings.html",
        all_bookings=all_bookings,
        page=page,
        total_pages=total_pages,
        table_raw_colors=table_raw_colors
    )

@bookings_rt.route("/view_booking", methods=["GET"])
def view_booking():
    booking_id = request.args.get("booking_id")
    booking = Booking.view_booking(booking_id)

    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings.all_bookings"))

    return render_template("admin/view_booking.html", booking=booking)

@bookings_rt.route("/update_booking", methods=["GET", "POST"])
def update_booking():
    booking_id = request.form.get("booking_id") or request.args.get("booking_id")
    if not booking_id:
        flash("Booking ID is required.", "danger")
        return redirect(url_for("bookings.all_bookings"))
    
    # Fetch booking details
    booking = Booking.view_booking(booking_id)
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings.all_bookings"))
    
    # Handle GET (show form)
    if request.method == "GET":
        return render_template("admin/update_booking.html", booking=booking)
    
    # Handle POST (update form submission)
    if request.method == "POST":
        quantity = request.form.get("quantity")
        status = request.form.get("status")

        if status=="Cancelled":
            flash("Cannot update a cancelled booking.", "danger")
            return redirect(url_for("bookings.update_booking", booking_id=booking_id))


        # Input validation
        if status not in ["Booked", "Cancelled"]:
            flash("Invalid status format.", "danger")
            return redirect(url_for("bookings.update_booking", booking_id=booking_id))

        # Update booking in the database
        success = Booking.update_booking(booking_id,quantity, status)
        if not success:
            flash("Failed to update booking.", "danger")
        else:
            flash("Booking updated successfully.", "success")

    # Redirect properly after POST
    return redirect(url_for("bookings.all_bookings"))

@bookings_rt.route("/book_now", methods=["POST"])
def book_now():
    if "user_id" not in session:
        flash("Please login first.", "danger")
        return redirect(url_for("auth.login"))

    event_id = request.form.get("event_id") or request.args.get("event_id")
    check_event_id = Event().get_event_detail(event_id)

    if not check_event_id:
        flash("Event ID is required to book.", "danger")
        return redirect(url_for("events.event_types"))
    
    quantity = request.form.get("quantity") or request.args.get("quantity")

    booking = Booking(user_id=session["user_id"], event_id=event_id, quantity=quantity)
    booking.save()
    flash("Event booked successfully!", "success")

    return render_template("front_end/bookings/booking_successfull.html", event_id=event_id, quantity=quantity)

@bookings_rt.route("/delete_booking", methods=["POST"])
def delete_booking():
    booking_id = request.form.get("booking_id")
    if not booking_id:
        flash("Booking ID is required.", "danger")
        return redirect(url_for("bookings.all_bookings"))
    
    # Fetch booking details
    booking = Booking.get_by_id(booking_id)
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings.all_bookings"))
    
    # Delete booking
    success = Booking.delete_booking(booking_id)
    if not success:
        flash("Failed to delete booking.", "danger")
    else:
        flash("Booking deleted successfully.", "success")

    return redirect(url_for("bookings.all_bookings"))