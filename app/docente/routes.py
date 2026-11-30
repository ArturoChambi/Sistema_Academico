from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.docente import docente_bp
from app.utils.decorators import role_required
from app.admin.models import Asignacion, Horario

@docente_bp.route('/dashboard')
@login_required
@role_required('docente')
def dashboard():
    # Buscamos el perfil del docente
    docente = current_user.docente
    
    if not docente:
        flash('No se encontró un perfil de docente para esta cuenta.', 'danger')
        return redirect(url_for('auth.logout'))

    # Buscamos sus asignaciones (materias y cursos que dicta)
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    
    # Buscamos su horario basado en esas asignaciones
    horarios = []
    if asignaciones:
        asignacion_ids = [a.id for a in asignaciones]
        horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                .order_by(Horario.dia_semana, Horario.hora_inicio).all()

    return render_template('docente/dashboard.html', 
                           docente=docente, 
                           asignaciones=asignaciones, 
                           horarios=horarios)
