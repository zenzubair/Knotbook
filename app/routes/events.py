# events listing details and management routes
import os
from flask import Blueprint, current_app
from flask import Blueprint, render_template ,request , flash ,redirect , url_for
from app.utils.validators import table_raw_colors, is_valid_username , is_valid_long_text ,is_valid_num ,is_valid_address , is_valid_price , login_required , role_required 
from app.models.event import Event
from app.models.category import Category
from app import mysql
from werkzeug.utils import secure_filename
import math

events_rt = Blueprint("events", __name__, url_prefix="/events")

# Allowed extensions
ALLOWED_FILE_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

# File extension validation
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_FILE_EXTENSIONS
    )

# List all events
@events_rt.route("/all_events")

def all_events():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    events = Event.get_all(offset=offset, per_page=per_page)
    return render_template("admin/all_events.html", events=events, page=page ,table_raw_colors = table_raw_colors )

# Event detail page
@events_rt.route("/<int:event_id>")
def event_detail(event_id):

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cur.fetchone()
    cur.close()
    return render_template("events/detail.html", event=event)

# Add Event  page
@events_rt.route("/add_event", methods=["GET", "POST"])
def add_event():
    all_category = Category.get_all()

    if request.method == "POST":

        # Get form data
        event_name = request.form.get("event_name")
        date = request.form.get("event_date")
        venue = request.form.get("venue")
        total_seats = request.form.get("total_seats")
        price = request.form.get("price")
        category_id = request.form.get("category_id")
        description = request.form.get("description")
        status = "active"
        available_seats = total_seats

        # Default image (in case upload fails)
        img_url = "../static/front_end/img/event.jpg"

        # Basic validation
        if not event_name or not category_id or not venue or not price:
            flash(f"All fields are required{ event_name, category_id , venue , price}.", "danger")
            return redirect(url_for("events.add_event"))

        if not is_valid_username(event_name):
            flash("Invalid Event name. use character number or spces. ","danger")
            return  redirect(url_for("events.add_event"))
        
        if not is_valid_address(date):
            flash("Invalid Event Date. Please select correct date ","danger")
            return  redirect(url_for("events.add_event"))
       
        if not is_valid_num(total_seats):
            flash("Invalid format of total seats.", "danger")
            return redirect(url_for("events.add_event"))
         
        if not is_valid_address(venue):
            flash("Invalid venu format. Please use letters, numbers, spaces, commas, periods, hyphens, and hash symbols","danger")
            return  redirect(url_for("events.add_event"))

        if not is_valid_price(price):
            flash("Invalid price format.", "danger")
            return redirect(url_for("events.add_event"))

        if not is_valid_num(category_id):
            flash("Invalid category id format.", "danger")
            return redirect(url_for("events.add_event"))
        
        if not is_valid_long_text(description):
            flash("Invalid Description.", "danger")
            return redirect(url_for("events.add_event"))
        
        # ✅ Step 1: Create the event first (without image)
        new_event = Event(
            event_name=event_name,
            date=date,
            total_seats=total_seats,
            available_seats=available_seats,
            category_id=category_id,
            venue=venue,
            price=price,
            description=description,
            status=status,
            img_url=img_url  # temporary
        )
        event_id = new_event.save(return_id=True) 

        # ✅ Step 2: Handle image upload now
        image_file = request.files.get("image")
        if image_file and allowed_file(image_file.filename):
            ext = image_file.filename.rsplit(".", 1)[1].lower()
            filename = f"event_{event_id}.{ext}"  # e.g., event_12.jpg
            save_path = os.path.join(current_app.config["UPLOAD_FOLDER_USER"], filename)
            image_file.save(save_path)

            img_url = f"../static/front_end/img/{filename}"

            # ✅ Step 3: Update event record with actual image URL
            Event.update_image(event_id, img_url)

        flash("Event created successfully!", "success")
        return redirect(url_for("events.add_event"))

    return render_template("admin/add_event.html", all_category=all_category)

# Update Event  page
@events_rt.route("/update_event", methods=["GET", "POST"])

def update_event():
    all_category = Category.get_all()

    event_id = request.args.get("event_id") or request.form.get("event_id")
    if not event_id:
        flash("Event ID is required to update an event.", "danger")
        return redirect(url_for("events.all_events"))

    event_detail = Event().get_event_detail(event_id)
    if not event_detail:
        flash("Event not found.", "danger")
        return redirect(url_for("events.all_events"))

    if request.method == "POST":
        # ✅ Handle file upload (only once)
        image_file = request.files.get("image")
        if image_file and allowed_file(image_file.filename):
            ext = image_file.filename.rsplit(".", 1)[1].lower()
            filename = f"event_{event_id}.{ext}"
            save_path = os.path.join(current_app.config["UPLOAD_FOLDER_USER"], filename)
            image_file.save(save_path)
            img_url = f"../static/front_end/img/{filename}"
        else:
            # Keep existing image if no new one uploaded
            img_url = event_detail.get("img_url", "../static/front_end/img/event.jpg")

        # Get form data
        event_name = request.form.get("event_name")
        date = request.form.get("date")
        venue = request.form.get("venue")
        total_seats = request.form.get("total_seats")
        price = request.form.get("price")
        category_id = request.form.get("category_id")
        description = request.form.get("description")
        status = request.form.get("status")

        # Validation
        if not all([event_name, category_id, venue, price, total_seats, date]):
            flash("All required fields must be filled.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        if not is_valid_username(event_name):
            flash("Invalid Event name. Use characters, numbers, or spaces.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))
        
        if not is_valid_address(date):
            flash("Invalid Event Date. Please select a valid date.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        if not is_valid_num(total_seats):
            flash("Invalid total seats format.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        if not is_valid_address(venue):
            flash("Invalid venue format. Use letters, numbers, spaces, commas, or hyphens.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        if not is_valid_price(price):
            flash("Invalid price format.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        if not is_valid_num(category_id):
            flash("Invalid category id format.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))
        
        if not is_valid_long_text(description):
            flash("Invalid Description.", "danger")
            return redirect(url_for("events.update_event", event_id=event_id))

        # ✅ Update the existing event
        updated_event = Event(
            event_id=event_id,
            event_name=event_name,
            date=date,
            total_seats=total_seats,
            available_seats=total_seats,  # optional: adjust if needed
            category_id=category_id,
            venue=venue,
            price=price,
            description=description,
            status=status,
            img_url=img_url
        )
        updated_event.update(return_id=True)  # <-- assumes you have an update() method

        flash("Event updated successfully!", "success")
        return redirect(url_for("events.update_event", event_id=event_id))

    return render_template("admin/update_event.html", all_category=all_category, event_detail=event_detail)

# view Event  page
@events_rt.route("/view_event", methods=["GET", "POST"])
def view_event():   
    print("hello")
    all_category = Category.get_all()

    event_id = request.args.get("event_id") or request.form.get("event_id")
    if not event_id:
        flash("Event ID is required to view an event.", "danger")
        return redirect(url_for("events.all_events"))

    event_detail = Event().get_event_detail(event_id)
    if not event_detail:
        flash("Event not found.", "danger")
        return redirect(url_for("events.all_events"))

    return render_template("admin/view_event.html", all_category=all_category, event_detail=event_detail)

@events_rt.route("/delete_event" , methods= ['POST' , 'GET' ])
def delete_event():
    if request.method == "POST":
        event_id = request.form.get('event_id')
        
        if not is_valid_num(event_id):
            flash("Invalid event ID. It should be number. ","danger")
            return  redirect(url_for("categories.all_event"))
        
        data = Event(event_id=event_id)
        data.delete()

        flash("event has been Deleted successfully..!", "success")
        return redirect(url_for("categories.all_event"))

    return render_template("admin/all_event.html")

@events_rt.route("/event_type", methods=["GET", "POST"])
def event_type():
    category_id = request.args.get("category_id") or request.form.get("category_id")
    page = request.args.get("page", 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page

    events = Event.all_event_types(per_page=per_page, offset=offset)

    # ADD THIS PART (calculate total pages)
    total = Event.event_count()   # you must create this function
    total_pages = math.ceil(total / per_page)

    if not category_id:
        flash("No category selected.", "warning")
        return redirect(url_for("events.event_type"))
    
    events = Event.get_event_types(category_id)

    return render_template("front_end/events/event_types.html", events=events , page=page, total_pages=total_pages)

@events_rt.route("/book_event_details", methods=["GET", "POST"])
def book_event():
    event_id = request.args.get("event_id") or request.form.get("event_id")
    
    if not event_id:
        flash("No event selected.", "warning")
        return redirect(url_for("events.event_type"))
    
    event_details = Event().get_event_detail(event_id)

    return render_template("front_end/events/book_event_details.html", event_details=event_details)

@events_rt.route("/all_event_types", methods=["GET", "POST"])
def all_event_types():
    page = request.args.get("page", 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page

    events = Event.all_event_types(per_page=per_page, offset=offset)

    # ADD THIS PART (calculate total pages)
    total = Event.event_count()   # you must create this function
    total_pages = math.ceil(total / per_page)

    return render_template(
        "front_end/events/all_event_types.html",
        events=events,
        page=page,
        total_pages=total_pages
    )