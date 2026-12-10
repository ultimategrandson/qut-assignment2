from flask import Flask, render_template
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException

mysql = MySQL();

def create_app(host: str, user: str, password: str, database: str, secret_key: str):
    app = Flask(__name__)
    app.debug = False # set to false on release
    
    app.config["SECRET_KEY"] = secret_key
    app.config["MYSQL_HOST"] = host
    app.config["MYSQL_USER"] = user
    app.config["MYSQL_PASSWORD"] = password
    app.config["MYSQL_DB"] = database
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)

    from . import views
    app.register_blueprint(views.main)

    @app.errorhandler(HTTPException)
    def all_exceptions(error: HTTPException):
        return render_template(
            "error.html",
            code=error.code,
            heading=error.name,
            message=error.description
        ), error.code

    return app