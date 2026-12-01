from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.estudiante import estudiante_bp
from app.utils.decorators import role_required
from app.admin.models import Asignacion, Horario, Ponderacion, Calificacion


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

    horarios_por_dia = {'Lunes': [], 'Martes': [], 'Miércoles': [], 'Jueves': [], 'Viernes': [], 'Sábado': []}
    ponderaciones_por_materia = {}
    
    if estudiante.paralelo_id:
        asignaciones = Asignacion.query.filter_by(paralelo_id=estudiante.paralelo_id).all()
        asignacion_ids = [a.id for a in asignaciones]
        
        if asignacion_ids:
            # Obtenemos los horarios
            horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                    .order_by(Horario.hora_inicio).all()
            
            # Los agrupamos por día
            for h in horarios:
                if h.dia_semana in horarios_por_dia:
                    horarios_por_dia[h.dia_semana].append(h)
            
            # Obtenemos las ponderaciones
            for asig in asignaciones:
                ponderaciones_por_materia[asig.id] = Ponderacion.query.filter_by(asignacion_id=asig.id).all()

    # Notas del estudiante agrupadas
    mis_notas_agrupadas = []
    todas_mis_notas = Calificacion.query.filter_by(estudiante_id=estudiante.id).all()
    
    agrupado = {}
    for c in todas_mis_notas:
        asignacion_id = c.ponderacion.asignacion_id
        if asignacion_id not in agrupado:
            agrupado[asignacion_id] = {
                'materia': c.ponderacion.asignacion.materia.nombre,
                'asignacion_id': asignacion_id,
                'notas': {},
                'nota_final': 0.0
            }
        agrupado[asignacion_id]['notas'][c.ponderacion.id] = c.nota
        agrupado[asignacion_id]['nota_final'] += (c.nota * c.ponderacion.porcentaje / 100)

    mis_notas_agrupadas = list(agrupado.values())

    return render_template('estudiante/dashboard.html', 
                           estudiante=estudiante, 
                           horarios_por_dia=horarios_por_dia,
                           ponderaciones_por_materia=ponderaciones_por_materia,
                           mis_notas=mis_notas_agrupadas)