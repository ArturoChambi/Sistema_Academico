from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.estudiante import estudiante_bp
from app.utils.decorators import role_required
from app.admin.models import Asignacion, Horario, Calificacion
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
    # Si el estudiante tiene un paralelo asignado, buscamos los horarios de ese paralelo
    if estudiante.paralelo_id:
        # Buscamos las materias que se dictan en su paralelo
        asignaciones = Asignacion.query.filter_by(paralelo_id=estudiante.paralelo_id).all()
        asignacion_ids = [a.id for a in asignaciones]
        
        # Buscamos los horarios de esas asignaciones
        if asignacion_ids:
            horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                    .order_by(Horario.dia_semana, Horario.hora_inicio).all()
            
    mis_notas = Calificacion.query.filter_by(estudiante_id=estudiante.id).all()
    # Renderizamos la plantilla del estudiante
    return render_template('estudiante/dashboard.html', 
                           estudiante=estudiante, 
                           horarios=horarios,
                           mis_notas=mis_notas)
    
   
