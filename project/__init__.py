import os
from flask import Flask, render_template
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect

mysql = MySQL()


def create_app():
    app = Flask(__name__)
    app.debug = False

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "local-development-key-change-before-deployment"
    )
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    CSRFProtect(app)

    # Keep the supplied MySQL database connection settings unchanged.
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "library"
    app.config["MYSQL_PASSWORD"] = "library"
    app.config["MYSQL_DB"] = "library"
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)

    from . import views
    app.register_blueprint(views.main)

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html",
            code=403, heading="Access denied",
            message="You do not have permission to access this page."
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html",
            code=404, heading="Page not found",
            message="The requested page or collection item could not be found."
        ), 404

    @app.errorhandler(500)
    def server_error(error):
        try:
            mysql.connection.rollback()
        except Exception:
            pass
        return render_template("error.html",
            code=500, heading="Something went wrong",
            message="The request could not be completed. Please try again."
        ), 500

    return app