from flask import Flask
from flask_mysqldb import MySQL

mysql = MySQL();

def create_app():
    app = Flask(__name__)
    app.debug = True # set to false on release
    
    app.config["SECRET_KEY"] = "SecretKey123"
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "library"
    app.config["MYSQL_PASSWORD"] = "library"
    app.config["MYSQL_DB"] = "library"
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)

    from . import views
    app.register_blueprint(views.main)

    return app

