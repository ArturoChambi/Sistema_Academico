from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.estudiante import estudiante_bp
from app.utils.decorators import role_required
from app.admin.models import Asignacion, Horario, Ponderacion, Calificacion


@estudiante_bp.route('/dashboard')
@login_required
@role_required('estudiante')
def dashboard():
    estudiante = current_user.estudiante
    
    if not estudiante:
        flash('No se encontró un perfil de estudiante para esta cuenta.', 'danger')
        return redirect(url_for('auth.logout'))

    horarios = []
    ponderaciones_por_materia = {}
    
    if estudiante.paralelo_id:
        asignaciones = Asignacion.query.filter_by(paralelo_id=estudiante.paralelo_id).all()
        asignacion_ids = [a.id for a in asignaciones]
        
        if asignacion_ids:
            # 1. Horarios
            horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                    .order_by(Horario.dia_semana, Horario.hora_inicio).all()
            
            # 2. Ponderaciones (para las columnas dinámicas)
            for asig in asignaciones:
                ponderaciones_por_materia[asig.id] = Ponderacion.query.filter_by(asignacion_id=asig.id).all()

    # 3. Notas del estudiante agrupadas y con promedio final
    mis_notas_agrupadas = []
    
    # Buscamos todas las calificaciones de este estudiante
    todas_mis_notas = Calificacion.query.filter_by(estudiante_id=estudiante.id).all()
    
    agrupado = {}
    for c in todas_mis_notas:
        asignacion_id = c.ponderacion.asignacion_id
        
        if asignacion_id not in agrupado:
            agrupado[asignacion_id] = {
                'materia': c.ponderacion.asignacion.materia.nombre,
                'asignacion_id': asignacion_id,
                'notas': {}, # {ponderacion_id: nota}
                'nota_final': 0.0
            }
        
        agrupado[asignacion_id]['notas'][c.ponderacion.id] = c.nota
        agrupado[asignacion_id]['nota_final'] += (c.nota * c.ponderacion.porcentaje / 100)

    mis_notas_agrupadas = list(agrupado.values())

    return render_template('estudiante/dashboard.html', 
                           estudiante=estudiante, 
                           horarios=horarios,
                           ponderaciones_por_materia=ponderaciones_por_materia,
                           mis_notas=mis_notas_agrupadas)