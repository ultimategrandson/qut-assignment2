from flask import Flask, render_template
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect

mysql = MySQL()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.debug = False  # set to false on release

    app.config["SECRET_KEY"] = "SecretKey123"
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "library"
    app.config["MYSQL_PASSWORD"] = "library"
    app.config["MYSQL_DB"] = "library"
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)
    csrf.init_app(app)

    from . import views
    app.register_blueprint(views.main)

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template(
            "error.html",
            code=404,
            heading="Page Not Found",
            message="The page or collection item you requested could not be found."
        ), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template(
            "error.html",
            code=500,
            heading="Internal Server Error",
            message="Something went wrong on our end while processing your request."
        ), 500

    return app
