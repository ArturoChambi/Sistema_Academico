from flask import Blueprint
import os

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))
docente_bp = Blueprint('docente', __name__, template_folder=template_dir)

from app.docente import routes