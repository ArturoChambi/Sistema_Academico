from flask import Blueprint
import os

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))
admin_bp = Blueprint('admin', __name__, template_folder=template_dir)

from app.admin import routes