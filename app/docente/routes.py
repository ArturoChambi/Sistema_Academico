from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app.docente import docente_bp
from app.utils.decorators import role_required
from app.extensions import db
from app.admin.models import Asignacion, Horario, Calificacion, Ponderacion
from app.docente.forms import CalificacionForm, PonderacionForm
from app.estudiante.models import Estudiante

@docente_bp.route('/dashboard')
@login_required
@role_required('docente')
def dashboard():
    docente = current_user.docente
    if not docente:
        return redirect(url_for('auth.logout'))

    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    horarios = []
    if asignaciones:
        asignacion_ids = [a.id for a in asignaciones]
        horarios = Horario.query.filter(Horario.asignacion_id.in_(asignacion_ids))\
                                .order_by(Horario.dia_semana, Horario.hora_inicio).all()

    # Traemos las calificaciones que ha puesto este docente (en sus materias)
    materias_docente = [a.materia_id for a in asignaciones]
    calificaciones = Calificacion.query.join(Ponderacion).filter(Ponderacion.asignacion_id.in_([a.id for a in asignaciones])).all() if asignaciones else []
    return render_template('docente/dashboard.html', 
                           docente=docente, 
                           asignaciones=asignaciones, 
                           horarios=horarios,
                           calificaciones=calificaciones)

@docente_bp.route('/calificaciones/seleccionar', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def seleccionar_ponderacion():
    docente = current_user.docente
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    asignacion_ids = [a.id for a in asignaciones]
    
    ponderaciones = Ponderacion.query.filter(Ponderacion.asignacion_id.in_(asignacion_ids)).all() if asignacion_ids else []
    
    if request.method == 'POST':
        ponderacion_id = request.form.get('ponderacion_id')
        return redirect(url_for('docente.calificar_masivo', ponderacion_id=ponderacion_id))
        
    return render_template('docente/seleccionar_ponderacion.html', ponderaciones=ponderaciones)

@docente_bp.route('/calificaciones/masivo/<int:ponderacion_id>', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def calificar_masivo(ponderacion_id):
    ponderacion = Ponderacion.query.get_or_404(ponderacion_id)
    asignacion = ponderacion.asignacion
    
    # Buscamos a todos los estudiantes del paralelo de esta asignación
    estudiantes = Estudiante.query.filter_by(paralelo_id=asignacion.paralelo_id).all()
    
    if request.method == 'POST':
        # Guardamos las notas que vienen de la tabla
        for est in estudiantes:
            nota_valor = request.form.get(f'nota_{est.id}')
            if nota_valor:
                # Verificamos si ya existe la nota
                calificacion = Calificacion.query.filter_by(
                    estudiante_id=est.id, 
                    ponderacion_id=ponderacion.id
                ).first()
                
                if calificacion:
                    calificacion.nota = float(nota_valor)
                else:
                    nueva_cal = Calificacion(
                        estudiante_id=est.id,
                        ponderacion_id=ponderacion.id,
                        nota=float(nota_valor)
                    )
                    db.session.add(nueva_cal)
        db.session.commit()
        flash('Notas guardadas exitosamente.', 'success')
        return redirect(url_for('docente.dashboard'))

    # Para mostrarlas en la tabla, armamos un diccionario de notas existentes
    notas_existentes = {c.estudiante_id: c.nota for c in ponderacion.calificaciones}
    
    return render_template('docente/calificar_masivo.html', 
                           ponderacion=ponderacion, 
                           estudiantes=estudiantes, 
                           notas_existentes=notas_existentes)


@docente_bp.route('/ponderaciones', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def configurar_ponderaciones():
    docente = current_user.docente
    form = PonderacionForm()
    
    # Solo puede configurar sus propias asignaciones
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    form.asignacion_id.choices = [(a.id, f"{a.materia.nombre} - {a.paralelo.nombre}") for a in asignaciones]

    if form.validate_on_submit():
        asignacion_id = form.asignacion_id.data
        
        # Borramos las ponderaciones anteriores de esta asignación para sobrescribirlas
        Ponderacion.query.filter_by(asignacion_id=asignacion_id).delete()
        
        # Creamos las nuevas (si es que el docente llenó los campos)
        evaluaciones = [
            (form.eval1_nombre.data, form.eval1_porcentaje.data),
            (form.eval2_nombre.data, form.eval2_porcentaje.data),
            (form.eval3_nombre.data, form.eval3_porcentaje.data),
            (form.eval4_nombre.data, form.eval4_porcentaje.data)
        ]
        
        for nombre, porcentaje in evaluaciones:
            if nombre and porcentaje:
                nueva_pond = Ponderacion(
                    asignacion_id=asignacion_id,
                    nombre_evaluacion=nombre,
                    porcentaje=porcentaje
                )
                db.session.add(nueva_pond)
                
        db.session.commit()
        flash('Ponderaciones guardadas correctamente.', 'success')
        return redirect(url_for('docente.dashboard'))

    return render_template('docente/ponderaciones.html', form=form)