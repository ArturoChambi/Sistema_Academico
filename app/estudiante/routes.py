from flask import render_template
from flask_login import login_required
from app.estudiante import estudiante_bp
from app.utils.decorators import role_required

@estudiante_bp.route('/dashboard')
@login_required
@role_required('estudiante')
def dashboard():
    return render_template('estudiante/dashboard.html')


@estudiante_bp.route('/materias')
@login_required
@role_required('estudiante')
def materias():
    return render_template('estudiante/materias.html')
