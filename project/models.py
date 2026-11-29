import os
from flask_mysqldb import MySQL

mysql = MySQL()

def get_user_by_email(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, email FROM user WHERE email = %s", (email))