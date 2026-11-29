from flask import Blueprint
import os

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))
estudiante_bp = Blueprint('estudiante', __name__, template_folder=template_dir)

from app.estudiante import routes