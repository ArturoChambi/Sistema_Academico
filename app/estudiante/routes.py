from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.estudiante import estudiante_bp
from app.utils.decorators import role_required
from app.admin.models import Asignacion, Horario, Ponderacion, Calificacion


@estudiante_bp.route('/dashboard')
@login_required
@role_required('estudiante')
def dashboard():
    # Buscamos el perfil del estudiante asociado al usuario logueado
    estudiante = current_user.estudiante
    
    # Si por alguna razón el usuario no tiene perfil de estudiante, lo devolvemos
    if not estudiante:
        flash('No se encontró un perfil de estudiante para esta cuenta.', 'danger')
        return redirect(url_for('auth.logout'))

    horarios = []
    ponderaciones = []
    
    # Si el estudiante tiene un paralelo asignado, buscamos sus datos académicos
    if estudiante.paralelo_id:
        # 1. Buscamos las asignaciones de su paralelo
        asignaciones = Asignacion.query.filter_by(paralelo_id=estudiante.paralelo_id).all()
        asignacion_ids = [a.id for a in asignaciones]
        
        if asignacion_ids:
            # 2. Buscamos los horarios de esas asignaciones
            horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                    .order_by(Horario.dia_semana, Horario.hora_inicio).all()
            
            # 3. Buscamos las ponderaciones de esas asignaciones
            ponderaciones = Ponderacion.query.filter(Ponderacion.asignacion_id.in_(asignacion_ids)).all()

    # 4. Buscamos las notas del estudiante (con la nueva estructura)
    mis_notas = Calificacion.query.filter_by(estudiante_id=estudiante.id).all()

    return render_template('estudiante/dashboard.html', 
                           estudiante=estudiante, 
                           horarios=horarios,
                           ponderaciones=ponderaciones,
                           mis_notas=mis_notas)