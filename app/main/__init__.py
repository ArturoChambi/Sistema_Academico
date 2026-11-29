from flask import Blueprint
import os


template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))

main_bp = Blueprint('main', __name__, template_folder=template_dir)

from app.main import routes