from flask import Blueprint, render_template ,request , flash ,redirect , url_for
from app.utils.validators import table_raw_colors, is_valid_username , is_valid_long_text ,is_valid_email ,is_valid_address , is_valid_price , login_required , role_required 
from app.models.event import Event
from app.models.user import User

main_rt = Blueprint("main", __name__)

# Homepage / index
@main_rt.route("/")
def index():
    # Show latest 5 events on homepage
    events = Event.get_all()[:5]
    return render_template("front_end/index.html", events=events)



# Gallery page
@main_rt.route("/gallery")
def gallery():
    return render_template("front_end/gallery.html")    

# Help page
@main_rt.route("/help")
def help():
    return render_template("front_end/help.html")