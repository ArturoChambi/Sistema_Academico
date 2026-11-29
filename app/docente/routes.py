from flask import render_template
from flask_login import login_required
from app.docente import docente_bp
from app.utils.decorators import role_required

@docente_bp.route('/dashboard')
@login_required
@role_required('docente')
def dashboard():
    return render_template('docente/dashboard.html')