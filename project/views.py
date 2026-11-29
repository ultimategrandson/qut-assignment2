from flask import Blueprint

bp = Blueprint('main', __name__)

# Landing page
@bp.route('/')
def index():
    return ""

# Login page
@bp.route('/login', methods=['GET','POST'])
def login():
    return ""