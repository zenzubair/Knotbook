from flask import Flask
from flask_mysqldb import MySQL
import os
from config import Config

mysql = MySQL()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Upload folder config
    app.config["UPLOAD_FOLDER_USER"] = os.path.join(
        app.root_path, "static", "front_end", "img"
    )

    # Initialize MySQL
    mysql.init_app(app)

    # Import blueprints
    from app.routes.auth import auth_rt
    from app.routes.events import events_rt
    from app.routes.bookings import bookings_rt
    from app.routes.admin import admin_rt
    from app.routes.main import main_rt
    from app.routes.categories import categories_rt
    from app.routes.users import users_rt
    from app.routes.messages import messages_rt

    # Register blueprints
    app.register_blueprint(auth_rt)
    app.register_blueprint(events_rt)
    app.register_blueprint(bookings_rt)
    app.register_blueprint(admin_rt)
    app.register_blueprint(main_rt)
    app.register_blueprint(categories_rt)
    app.register_blueprint(users_rt)
    app.register_blueprint(messages_rt)

    # import your blueprint
    from app.routes.payment import payments_rt

    # register blueprint
    app.register_blueprint(payments_rt)

    # Global categories for menu
    @app.context_processor
    def inject_categories():
        from app.models.category import Category
        try:
            categories = Category.get_all()
        except:
            categories = []   # avoids crash if DB is not ready
        return dict(menu_categories=categories)

    return app