from flask import render_template, flash, redirect, url_for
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

@docente_bp.route('/calificaciones/crear', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def crear_calificacion():
    form = CalificacionForm()
    docente = current_user.docente
    
    # 1. Buscamos las asignaciones del docente
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    
    # 2. Llenar select de estudiantes (solo de sus paralelos)
    paralelos_ids = [a.paralelo_id for a in asignaciones]
    estudiantes = Estudiante.query.filter(Estudiante.paralelo_id.in_(paralelos_ids)).all() if paralelos_ids else []
    form.estudiante_id.choices = [(e.id, f"{e.nombre} {e.apellido} ({e.paralelo.nombre})") for e in estudiantes]
    
    # 3. Llenar select de ponderaciones (solo las de sus asignaciones)
    asignacion_ids = [a.id for a in asignaciones]
    ponderaciones = Ponderacion.query.filter(Ponderacion.asignacion_id.in_(asignacion_ids)).all() if asignacion_ids else []
    # Mostramos "Materia - Evaluacion (Porcentaje)"
    form.ponderacion_id.choices = [
        (p.id, f"{p.asignacion.materia.nombre} - {p.nombre_evaluacion} ({p.porcentaje}%)") 
        for p in ponderaciones
    ]

    if form.validate_on_submit():
        # Verificamos si ya existe una nota para ese estudiante en esa ponderación
        nota_existente = Calificacion.query.filter_by(
            estudiante_id=form.estudiante_id.data,
            ponderacion_id=form.ponderacion_id.data
        ).first()
        
        if nota_existente:
            nota_existente.nota = form.nota.data
            flash('Calificación actualizada correctamente.', 'success')
        else:
            nueva_nota = Calificacion(
                estudiante_id=form.estudiante_id.data,
                ponderacion_id=form.ponderacion_id.data,
                nota=form.nota.data
            )
            db.session.add(nueva_nota)
            flash('Calificación registrada correctamente.', 'success')
            
        db.session.commit()
        return redirect(url_for('docente.dashboard'))

    return render_template('docente/crear_calificacion.html', form=form)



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