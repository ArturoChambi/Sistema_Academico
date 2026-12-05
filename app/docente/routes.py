from flask import render_template, flash, redirect, url_for, request, Response
from flask_login import login_required, current_user
from app.docente import docente_bp
from app.utils.decorators import role_required
from app.extensions import db
from app.admin.models import Asignacion, Horario, Calificacion, Ponderacion
from app.docente.forms import PonderacionForm
from app.estudiante.models import Estudiante
import csv
import io
@docente_bp.route('/dashboard', methods=['GET', 'POST'])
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

    # Variables para la tabla de calificar
    asignacion_seleccionada = request.args.get('asignacion_id', type=int)
    ponderaciones = []
    estudiantes = []
    notas_existentes = {}

    # Si el docente ya seleccionó un curso, cargamos sus datos
    if asignacion_seleccionada:
        asignacion = Asignacion.query.get_or_404(asignacion_seleccionada)
        ponderaciones = Ponderacion.query.filter_by(asignacion_id=asignacion.id).all()
        estudiantes = Estudiante.query.filter_by(paralelo_id=asignacion.paralelo_id).all()
        
        if ponderaciones:
            ponderacion_ids = [p.id for p in ponderaciones]
            for c in Calificacion.query.filter(Calificacion.ponderacion_id.in_(ponderacion_ids)).all():
                notas_existentes[(c.estudiante_id, c.ponderacion_id)] = c.nota

    # Guardar notas (POST)
    if request.method == 'POST':
        asignacion_id_post = request.form.get('asignacion_id')
        if asignacion_id_post:
            asignacion_post = Asignacion.query.get_or_404(int(asignacion_id_post))
            ponderaciones_post = Ponderacion.query.filter_by(asignacion_id=asignacion_post.id).all()
            estudiantes_post = Estudiante.query.filter_by(paralelo_id=asignacion_post.paralelo_id).all()
            
            try:
                for est in estudiantes_post:
                    for pond in ponderaciones_post:
                        campo_nombre = f"nota_{est.id}_{pond.id}"
                        nota_valor = request.form.get(campo_nombre)
                        
                        if nota_valor and str(nota_valor).strip() != "":
                            try:
                                nota_float = float(nota_valor)
                            except ValueError:
                                continue 
                                
                            calificacion = Calificacion.query.filter_by(
                                estudiante_id=est.id, 
                                ponderacion_id=pond.id
                            ).first()
                            
                            if calificacion:
                                calificacion.nota = nota_float
                            else:
                                nueva_cal = Calificacion(
                                    estudiante_id=est.id,
                                    ponderacion_id=pond.id,
                                    nota=nota_float
                                )
                                db.session.add(nueva_cal)
                db.session.commit()
                flash('Calificaciones guardadas exitosamente.', 'success')
                return redirect(url_for('docente.dashboard', asignacion_id=asignacion_id_post))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al guardar las notas: {str(e)}', 'danger')

    # Para las calificaciones agrupadas del panel (pestaña de calificaciones)
    calificaciones_agrupadas = []
    if asignaciones:
        asignacion_ids = [a.id for a in asignaciones]
        todas_las_notas = Calificacion.query.join(Ponderacion).filter(
            Ponderacion.asignacion_id.in_(asignacion_ids)
        ).all()
        
        agrupado = {}
        for c in todas_las_notas:
            key = (c.estudiante.id, c.ponderacion.asignacion_id)
            if key not in agrupado:
                agrupado[key] = {
                    'estudiante': c.estudiante,
                    'materia': c.ponderacion.asignacion.materia.nombre,
                    'asignacion_id': c.ponderacion.asignacion_id,
                    'notas': {},
                    'nota_final': 0.0
                }
            agrupado[key]['notas'][c.ponderacion.id] = c.nota
            agrupado[key]['nota_final'] += (c.nota * c.ponderacion.porcentaje / 100)
        calificaciones_agrupadas = list(agrupado.values())

    return render_template('docente/dashboard.html', 
                           docente=docente, 
                           asignaciones=asignaciones, 
                           horarios=horarios,
                           calificaciones=calificaciones_agrupadas,
                           asignacion_seleccionada=asignacion_seleccionada,
                           ponderaciones=ponderaciones,
                           estudiantes=estudiantes,
                           notas_existentes=notas_existentes)





@docente_bp.route('/ponderaciones', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def configurar_ponderaciones():
    docente = current_user.docente
    form = PonderacionForm()
    
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    if not asignaciones:
        flash('No tienes materias asignadas.', 'warning')
        return redirect(url_for('docente.dashboard'))
        
    form.asignacion_id.choices = [(a.id, f"{a.materia.nombre} - {a.paralelo.nombre}") for a in asignaciones]

    if form.validate_on_submit():
        asignacion_id = form.asignacion_id.data
        if not asignacion_id:
            flash('Debes seleccionar una materia válida.', 'danger')
            return render_template('docente/ponderaciones.html', form=form)

        try:
            # 1. Borramos las ponderaciones anteriores de esta asignación
            Ponderacion.query.filter_by(asignacion_id=asignacion_id).delete()
            
            # 2. Recorremos la lista dinámica de evaluaciones
            for eval_item in form.evaluaciones.data:
                nombre = eval_item.get('nombre_evaluacion')
                porcentaje = eval_item.get('porcentaje')
                
                if nombre and str(nombre).strip() != "":
                    porc_val = porcentaje if porcentaje is not None else 0.0
                    nueva_pond = Ponderacion(
                        asignacion_id=asignacion_id,
                        nombre_evaluacion=nombre,
                        porcentaje=porc_val
                    )
                    db.session.add(nueva_pond)
                    
            db.session.commit()
            flash('Ponderaciones guardadas correctamente.', 'success')
            return redirect(url_for('docente.dashboard'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error al guardar en la base de datos: {str(e)}', 'danger')
            return render_template('docente/ponderaciones.html', form=form)

    return render_template('docente/ponderaciones.html', form=form)

# CALIFICAR
@docente_bp.route('/calificar', methods=['GET', 'POST'])
@login_required
@role_required('docente')
def calificar():
    docente = current_user.docente
    asignaciones = Asignacion.query.filter_by(docente_id=docente.id).all()
    
    if not asignaciones:
        flash('No tienes materias asignadas.', 'warning')
        return redirect(url_for('docente.dashboard'))

    # Variables por defecto
    asignacion_seleccionada = None
    ponderaciones = []
    estudiantes = []
    notas_existentes = {}

    if request.method == 'POST':
        # --- GUARDAR NOTAS ---
        asignacion_id = request.form.get('asignacion_id')
        if asignacion_id:
            asignacion = Asignacion.query.get_or_404(int(asignacion_id))
            ponderaciones_bd = Ponderacion.query.filter_by(asignacion_id=asignacion.id).all()
            estudiantes_bd = Estudiante.query.filter_by(paralelo_id=asignacion.paralelo_id).all()
            
            try:
                for est in estudiantes_bd:
                    for pond in ponderaciones_bd:
                        campo_nombre = f"nota_{est.id}_{pond.id}"
                        nota_valor = request.form.get(campo_nombre)
                        
                        if nota_valor and str(nota_valor).strip() != "":
                            try:
                                nota_float = float(nota_valor)
                            except ValueError:
                                continue 
                                
                            calificacion = Calificacion.query.filter_by(
                                estudiante_id=est.id, 
                                ponderacion_id=pond.id
                            ).first()
                            
                            if calificacion:
                                calificacion.nota = nota_float
                            else:
                                nueva_cal = Calificacion(
                                    estudiante_id=est.id,
                                    ponderacion_id=pond.id,
                                    nota=nota_float
                                )
                                db.session.add(nueva_cal)
                db.session.commit()
                flash('Calificaciones guardadas exitosamente.', 'success')
                return redirect(url_for('docente.calificar', asignacion_id=asignacion_id))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al guardar las notas: {str(e)}', 'danger')
                
        else:
            flash('Error: No se identificó la materia.', 'danger')

    # --- LÓGICA PARA MOSTRAR LA TABLA (GET o después de guardar) ---
    # Ahora leemos el ID de la URL (GET), no solo del POST
    asignacion_seleccionada = request.args.get('asignacion_id', type=int)
    
    if asignacion_seleccionada:
        asignacion = Asignacion.query.get_or_404(asignacion_seleccionada)
        ponderaciones = Ponderacion.query.filter_by(asignacion_id=asignacion.id).all()
        estudiantes = Estudiante.query.filter_by(paralelo_id=asignacion.paralelo_id).all()
        
        if ponderaciones:
            ponderacion_ids = [p.id for p in ponderaciones]
            for c in Calificacion.query.filter(Calificacion.ponderacion_id.in_(ponderacion_ids)).all():
                notas_existentes[(c.estudiante_id, c.ponderacion_id)] = c.nota

    return render_template('docente/dashboard.html', 
                           docente=docente,
                           asignaciones=asignaciones,
                           horarios=[], # Se pueden seguir cargando si es necesario
                           asignacion_seleccionada=asignacion_seleccionada,
                           ponderaciones=ponderaciones,
                           estudiantes=estudiantes,
                           notas_existentes=notas_existentes,
                           calificaciones=[]) # No se usa en esta vista pero evita errores



#exportar csv
@docente_bp.route('/exportar-csv/<int:asignacion_id>')
@login_required
@role_required('docente')
def exportar_csv(asignacion_id):
    # Verificamos que el docente sea dueño de esta asignación
    asignacion = Asignacion.query.get_or_404(asignacion_id)
    if asignacion.docente_id != current_user.docente.id:
        flash('No tienes permiso para exportar esta materia.', 'danger')
        return redirect(url_for('docente.dashboard'))

    # Buscamos estudiantes y sus notas
    estudiantes = Estudiante.query.filter_by(paralelo_id=asignacion.paralelo_id).all()
    ponderaciones = Ponderacion.query.filter_by(asignacion_id=asignacion.id).all()
    
    # Creamos el archivo CSV en memoria
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Escribimos los encabezados (Carnet, Nombre, Materia, y cada Ponderación)
    headers = ['Carnet', 'Estudiante', 'Materia']
    for pond in ponderaciones:
        headers.append(f"{pond.nombre_evaluacion} ({pond.porcentaje}%)")
    headers.append('Nota Final')
    writer.writerow(headers)
    
    # Buscamos todas las notas de esta asignación
    todas_las_notas = Calificacion.query.join(Ponderacion).filter(Ponderacion.asignacion_id == asignacion.id).all()
    
    # Agrupamos las notas por estudiante para armar el CSV rápido
    notas_por_estudiante = {}
    for c in todas_las_notas:
        if c.estudiante_id not in notas_por_estudiante:
            notas_por_estudiante[c.estudiante_id] = {}
        notas_por_estudiante[c.estudiante_id][c.ponderacion_id] = c.nota

    # Llenamos los datos de cada estudiante
    for est in estudiantes:
        fila = [est.carnet_identidad, f"{est.nombre} {est.apellido}", asignacion.materia.nombre]
        
        nota_final = 0.0
        tiene_notas = False
        
        for pond in ponderaciones:
            nota_est = notas_por_estudiante.get(est.id, {}).get(pond.id, '')
            fila.append(nota_est)
            if nota_est != '':
                nota_final += (nota_est * pond.porcentaje / 100)
                tiene_notas = True
                
        # Si el estudiante tiene notas, calculamos el promedio
        if tiene_notas:
            fila.append(f"{nota_final:.2f}")
        else:
            fila.append("")
            
        writer.writerow(fila)
        
    # Preparamos la descarga del archivo
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=notas_{asignacion.materia.nombre}_{asignacion.paralelo.nombre}.csv"}
    )
