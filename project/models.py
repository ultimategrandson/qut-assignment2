from werkzeug.security import check_password_hash

from . import mysql

def get_user_by_email(email):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id, name, email, username, password_hash, user_group_id FROM user WHERE email = %s",
        (email,),
    )

    user = cur.fetchone()
    cur.close()

    return user

def check_login(email, password):
    user = get_user_by_email(email)

    if user and check_password_hash(user["password_hash"], password):
        user.pop("password_hash")
        return user

    return None
