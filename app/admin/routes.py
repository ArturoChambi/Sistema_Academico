from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.admin import admin_bp
from app.utils.decorators import role_required
from app.extensions import db
from app.estudiante.models import Estudiante
from app.auth.models import Usuario, Rol
from app.docente.models import Docente
from app.admin.forms import (EstudianteForm, ParaleloForm, DocenteForm, 
                             MateriaForm, AsignacionForm, HorarioForm)
from app.admin.models import Paralelo, Materia, Asignacion, Horario
from sqlalchemy import func
@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
      # 1. Contadores básicos
    total_estudiantes = Estudiante.query.count()
    total_paralelos = Paralelo.query.count()
    total_docentes = Docente.query.count()
    total_materias = Materia.query.count()
     # 2. Gráfico: Estudiantes por Paralelo
    query_paralelos = db.session.query(
        Paralelo.nombre, 
        func.count(Estudiante.id)
    ).outerjoin(Estudiante, Paralelo.id == Estudiante.paralelo_id)\
     .group_by(Paralelo.nombre).all()
     
    labels_paralelos = [row[0] for row in query_paralelos]
    data_paralelos = [row[1] for row in query_paralelos]
   # 3. Gráfico: Carga Docente (Materias asignadas)
    query_docentes = db.session.query(
        Docente.apellido,
        func.count(Asignacion.id)
    ).outerjoin(Asignacion, Docente.id == Asignacion.docente_id)\
     .group_by(Docente.apellido).all()
     
    labels_docentes = [row[0] for row in query_docentes]
    data_docentes = [row[1] for row in query_docentes]
    
    return render_template('admin/dashboard.html', 
                           total_estudiantes=total_estudiantes,
                           total_paralelos=total_paralelos,
                           total_docentes=total_docentes,
                           total_materias=total_materias,
                           labels_paralelos=labels_paralelos,
                           data_paralelos=data_paralelos,
                           labels_docentes=labels_docentes,
                           data_docentes=data_docentes)

# ==========================================
# CRUD DE ESTUDIANTES
# ==========================================

@admin_bp.route('/estudiantes')
@login_required
@role_required('admin')
def listar_estudiantes():
    estudiantes = Estudiante.query.all()
    return render_template('admin/estudiantes/listar.html', estudiantes=estudiantes)

@admin_bp.route('/estudiantes/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_estudiante():
    form = EstudianteForm()
    
    # Llenar el select de paralelos
    form.paralelo_id.choices = [(p.id, p.nombre) for p in Paralelo.query.all()]
    
    if form.validate_on_submit():
        # 1. Creamos un usuario para el estudiante (usaremos el carnet como username)
        # Verificamos que no exista ese username
        if Usuario.query.filter_by(username=form.carnet_identidad.data).first():
            flash('Ya existe un usuario con ese Carnet de Identidad.', 'danger')
            return render_template('admin/estudiantes/crear.html', form=form)
            
        rol_estudiante = Rol.query.filter_by(nombre='estudiante').first()
        
        nuevo_usuario = Usuario(username=form.carnet_identidad.data, rol_id=rol_estudiante.id)
        nuevo_usuario.set_password(form.carnet_identidad.data) # Contraseña por defecto = Carnet
        db.session.add(nuevo_usuario)
        db.session.flush() # Guarda temporalmente para obtener el ID del usuario
        
        # 2. Creamos el registro del estudiante
        nuevo_estudiante = Estudiante(
            usuario_id=nuevo_usuario.id,
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            carnet_identidad=form.carnet_identidad.data,
            fecha_nacimiento=form.fecha_nacimiento.data,
            paralelo_id=form.paralelo_id.data
        )
        
        db.session.add(nuevo_estudiante)
        db.session.commit()
        
        flash('Estudiante registrado exitosamente.', 'success')
        return redirect(url_for('admin.listar_estudiantes'))
        
    return render_template('admin/estudiantes/crear.html', form=form)

@admin_bp.route('/estudiantes/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_estudiante(id):
    estudiante = Estudiante.query.get_or_404(id)
    form = EstudianteForm(obj=estudiante)
    form.paralelo_id.choices = [(p.id, p.nombre) for p in Paralelo.query.all()]
    
    if form.validate_on_submit():
        # Actualizamos los datos
        estudiante.nombre = form.nombre.data
        estudiante.apellido = form.apellido.data
        estudiante.fecha_nacimiento = form.fecha_nacimiento.data
        estudiante.paralelo_id = form.paralelo_id.data
        
        # Si el carnet cambió, actualizamos el username del usuario
        if estudiante.carnet_identidad != form.carnet_identidad.data:
            if Usuario.query.filter_by(username=form.carnet_identidad.data).first():
                flash('Ya existe otro usuario con ese Carnet.', 'danger')
                return render_template('admin/estudiantes/editar.html', form=form, estudiante=estudiante)
            estudiante.carnet_identidad = form.carnet_identidad.data
            estudiante.usuario.username = form.carnet_identidad.data

        db.session.commit()
        flash('Estudiante actualizado correctamente.', 'success')
        return redirect(url_for('admin.listar_estudiantes'))
        
    return render_template('admin/estudiantes/editar.html', form=form, estudiante=estudiante)

@admin_bp.route('/estudiantes/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_estudiante(id):
    estudiante = Estudiante.query.get_or_404(id)
    usuario = estudiante.usuario
    
    # Al eliminar el usuario, la relación en cascada borra al estudiante
    db.session.delete(usuario) 
    db.session.commit()
    
    flash('Estudiante eliminado del sistema.', 'info')
    return redirect(url_for('admin.listar_estudiantes'))
# ==========================================
# CRUD DE PARALELOS
# ==========================================

@admin_bp.route('/paralelos')
@login_required
@role_required('admin')
def listar_paralelos():
    paralelos = Paralelo.query.all()
    return render_template('admin/paralelos/listar.html', paralelos=paralelos)

@admin_bp.route('/paralelos/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_paralelo():
    form = ParaleloForm()
    if form.validate_on_submit():
        nuevo_paralelo = Paralelo(
            nombre=form.nombre.data,
            nivel=form.nivel.data,
            capacidad=int(form.capacidad.data)
        )
        db.session.add(nuevo_paralelo)
        db.session.commit()
        flash('Paralelo creado exitosamente.', 'success')
        return redirect(url_for('admin.listar_paralelos'))
    return render_template('admin/paralelos/crear.html', form=form)

# ==========================================
# CRUD DE DOCENTES
# ==========================================
@admin_bp.route('/docentes/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_docente():
    form = DocenteForm()
    
    # Llenamos los selects de materia y paralelo
    form.materia_id.choices = [(0, '--- Opcional: Asignar materia ---')] + [(m.id, m.nombre) for m in Materia.query.all()]
    form.paralelo_id.choices = [(0, '--- Opcional: Asignar curso ---')] + [(p.id, p.nombre) for p in Paralelo.query.all()]
    
    if form.validate_on_submit():
        # 1. Verificar que el carnet no exista
        if Usuario.query.filter_by(username=form.carnet_identidad.data).first():
            flash('Ya existe un usuario con ese Carnet de Identidad.', 'danger')
            return render_template('admin/docentes/crear.html', form=form)
            
        try:
            # 2. Crear el Usuario
            rol_docente = Rol.query.filter_by(nombre='docente').first()
            nuevo_usuario = Usuario(username=form.carnet_identidad.data, rol_id=rol_docente.id)
            nuevo_usuario.set_password(form.carnet_identidad.data)
            db.session.add(nuevo_usuario)
            db.session.flush() # Guarda temporalmente para obtener el ID
            
            # 3. Crear el Docente
            nuevo_docente = Docente(
                usuario_id=nuevo_usuario.id,
                nombre=form.nombre.data,
                apellido=form.apellido.data,
                carnet_identidad=form.carnet_identidad.data,
                especialidad=form.especialidad.data,
                telefono=form.telefono.data
            )
            db.session.add(nuevo_docente)
            db.session.flush() # Para obtener el ID del docente

            # 4. Si el admin llenó los datos de asignación y horario, los creamos
            if form.materia_id.data and form.paralelo_id.data:
                nueva_asignacion = Asignacion(
                    docente_id=nuevo_docente.id,
                    materia_id=form.materia_id.data,
                    paralelo_id=form.paralelo_id.data
                )
                db.session.add(nueva_asignacion)
                db.session.flush() # Para obtener el ID de la asignación

                # 5. Si además llenó el horario, lo creamos
                if form.dia_semana.data and form.hora_inicio.data and form.hora_fin.data:
                    nuevo_horario = Horario(
                        asignacion_id=nueva_asignacion.id,
                        dia_semana=form.dia_semana.data,
                        hora_inicio=form.hora_inicio.data,
                        hora_fin=form.hora_fin.data,
                        aula=form.aula.data
                    )
                    db.session.add(nuevo_horario)

            db.session.commit()
            flash('Docente, asignación y horario registrados exitosamente.', 'success')
            return redirect(url_for('admin.listar_docentes'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error al guardar: {str(e)}', 'danger')
            
    return render_template('admin/docentes/crear.html', form=form)
@admin_bp.route('/docentes')
@login_required
@role_required('admin')
def listar_docentes():
    docentes = Docente.query.all()
    return render_template('admin/docentes/listar.html', docentes=docentes)

@admin_bp.route('/docentes/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_docente(id):
    docente = Docente.query.get_or_404(id)
    form = DocenteForm(obj=docente)
    
    if form.validate_on_submit():
        docente.nombre = form.nombre.data
        docente.apellido = form.apellido.data
        docente.especialidad = form.especialidad.data
        docente.telefono = form.telefono.data
        
        # Si cambia el carnet, actualizamos el username del usuario asociado
        if docente.carnet_identidad != form.carnet_identidad.data:
            if Usuario.query.filter_by(username=form.carnet_identidad.data).first():
                flash('Ya existe otro usuario con ese Carnet.', 'danger')
                return render_template('admin/docentes/editar.html', form=form, docente=docente)
            docente.carnet_identidad = form.carnet_identidad.data
            docente.usuario.username = form.carnet_identidad.data

        db.session.commit()
        flash('Docente actualizado correctamente.', 'success')
        return redirect(url_for('admin.listar_docentes'))
        
    return render_template('admin/docentes/editar.html', form=form, docente=docente)

@admin_bp.route('/docentes/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_docente(id):
    docente = Docente.query.get_or_404(id)
    usuario = docente.usuario
    
    # Al eliminar el usuario, la relación en cascada borra al docente
    db.session.delete(usuario) 
    db.session.commit()
    
    flash('Docente eliminado del sistema.', 'info')
    return redirect(url_for('admin.listar_docentes'))
# ==========================================
# CRUD DE MATERIAS
# ==========================================

@admin_bp.route('/materias')
@login_required
@role_required('admin')
def listar_materias():
    materias = Materia.query.all()
    return render_template('admin/materias/listar.html', materias=materias)

@admin_bp.route('/materias/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_materia():
    form = MateriaForm()
    if form.validate_on_submit():
        # Verificar que el código no se repita
        if Materia.query.filter_by(codigo=form.codigo.data).first():
            flash('Ya existe una materia con ese código.', 'danger')
            return render_template('admin/materias/crear.html', form=form)
            
        nueva_materia = Materia(
            nombre=form.nombre.data,
            codigo=form.codigo.data,
            descripcion=form.descripcion.data
        )
        db.session.add(nueva_materia)
        db.session.commit()
        flash('Materia creada exitosamente.', 'success')
        return redirect(url_for('admin.listar_materias'))
        
    return render_template('admin/materias/crear.html', form=form)
@admin_bp.route('/materias/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_materia(id):
    materia = Materia.query.get_or_404(id)
    form = MateriaForm(obj=materia)
    
    if form.validate_on_submit():
        # Verificar si el nuevo código ya existe en otra materia
        if materia.codigo != form.codigo.data:
            if Materia.query.filter_by(codigo=form.codigo.data).first():
                flash('Ya existe otra materia con ese código.', 'danger')
                return render_template('admin/materias/editar.html', form=form, materia=materia)
                
        materia.nombre = form.nombre.data
        materia.codigo = form.codigo.data
        materia.descripcion = form.descripcion.data
        
        db.session.commit()
        flash('Materia actualizada correctamente.', 'success')
        return redirect(url_for('admin.listar_materias'))
        
    return render_template('admin/materias/editar.html', form=form, materia=materia)

@admin_bp.route('/materias/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_materia(id):
    materia = Materia.query.get_or_404(id)
    
    # Opcional: Verificar si la materia tiene asignaciones antes de borrarla
    if materia.asignaciones:
        flash('No se puede eliminar la materia porque tiene docentes asignados.', 'danger')
        return redirect(url_for('admin.listar_materias'))
        
    db.session.delete(materia)
    db.session.commit()
    flash('Materia eliminada del sistema.', 'info')
    return redirect(url_for('admin.listar_materias'))

# ==========================================
# CRUD DE ASIGNACIONES (Docente - Materia - Paralelo)
# ==========================================

@admin_bp.route('/asignaciones')
@login_required
@role_required('admin')
def listar_asignaciones():
    asignaciones = Asignacion.query.all()
    return render_template('admin/asignaciones/listar.html', asignaciones=asignaciones)

@admin_bp.route('/asignaciones/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_asignacion():
    form = AsignacionForm()
    
    # Llenar los selects con los datos de la BD
    form.docente_id.choices = [(d.id, f"{d.nombre} {d.apellido}") for d in Docente.query.all()]
    form.materia_id.choices = [(m.id, m.nombre) for m in Materia.query.all()]
    form.paralelo_id.choices = [(p.id, p.nombre) for p in Paralelo.query.all()]
    
    if form.validate_on_submit():
        # Verificar si esta asignación ya existe (mismo docente, materia y paralelo)
        existe = Asignacion.query.filter_by(
            docente_id=form.docente_id.data,
            materia_id=form.materia_id.data,
            paralelo_id=form.paralelo_id.data
        ).first()
        
        if existe:
            flash('Esta asignación ya existe en el sistema.', 'warning')
            return redirect(url_for('admin.listar_asignaciones'))
            
        nueva_asignacion = Asignacion(
            docente_id=form.docente_id.data,
            materia_id=form.materia_id.data,
            paralelo_id=form.paralelo_id.data
        )
        db.session.add(nueva_asignacion)
        db.session.commit()
        flash('Asignación creada exitosamente.', 'success')
        return redirect(url_for('admin.listar_asignaciones'))
        
    return render_template('admin/asignaciones/crear.html', form=form)
@admin_bp.route('/asignaciones/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_asignacion(id):
    asignacion = Asignacion.query.get_or_404(id)
    form = AsignacionForm(obj=asignacion)
    
    form.docente_id.choices = [(d.id, f"{d.nombre} {d.apellido}") for d in Docente.query.all()]
    form.materia_id.choices = [(m.id, m.nombre) for m in Materia.query.all()]
    form.paralelo_id.choices = [(p.id, p.nombre) for p in Paralelo.query.all()]
    
    if form.validate_on_submit():
        asignacion.docente_id = form.docente_id.data
        asignacion.materia_id = form.materia_id.data
        asignacion.paralelo_id = form.paralelo_id.data
        db.session.commit()
        flash('Asignación actualizada.', 'success')
        return redirect(url_for('admin.listar_asignaciones'))
        
    return render_template('admin/asignaciones/editar.html', form=form, asignacion=asignacion)

@admin_bp.route('/asignaciones/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_asignacion(id):
    asignacion = Asignacion.query.get_or_404(id)
    db.session.delete(asignacion)
    db.session.commit()
    flash('Asignación eliminada.', 'info')
    return redirect(url_for('admin.listar_asignaciones'))
# ==========================================
# CRUD DE HORARIOS
# ==========================================

@admin_bp.route('/horarios')
@login_required
@role_required('admin')
def listar_horarios():
    horarios = Horario.query.order_by(Horario.dia_semana, Horario.hora_inicio).all()
    return render_template('admin/horarios/listar.html', horarios=horarios)

@admin_bp.route('/horarios/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_horario():
    form = HorarioForm()
    
    # Llenar el select de asignaciones con un texto descriptivo
    asignaciones = Asignacion.query.all()
    form.asignacion_id.choices = [
        (a.id, f"{a.materia.nombre} - {a.paralelo.nombre} (Prof: {a.docente.apellido})") 
        for a in asignaciones
    ]
    
    if form.validate_on_submit():
        # Validación básica: hora fin debe ser mayor a hora inicio
        if form.hora_fin.data <= form.hora_inicio.data:
            flash('La hora de fin debe ser posterior a la hora de inicio.', 'danger')
            return render_template('admin/horarios/crear.html', form=form)

        nuevo_horario = Horario(
            asignacion_id=form.asignacion_id.data,
            dia_semana=form.dia_semana.data,
            hora_inicio=form.hora_inicio.data,
            hora_fin=form.hora_fin.data,
            aula=form.aula.data
        )
        db.session.add(nuevo_horario)
        db.session.commit()
        flash('Horario registrado exitosamente.', 'success')
        return redirect(url_for('admin.listar_horarios'))
        
    return render_template('admin/horarios/crear.html', form=form)
@admin_bp.route('/horarios/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_horario(id):
    horario = Horario.query.get_or_404(id)
    form = HorarioForm(obj=horario)
    
    asignaciones = Asignacion.query.all()
    form.asignacion_id.choices = [
        (a.id, f"{a.materia.nombre} - {a.paralelo.nombre} (Prof: {a.docente.apellido})") 
        for a in asignaciones
    ]
    
    if form.validate_on_submit():
        if form.hora_fin.data <= form.hora_inicio.data:
            flash('La hora de fin debe ser posterior a la hora de inicio.', 'danger')
            return render_template('admin/horarios/editar.html', form=form, horario=horario)

        horario.asignacion_id = form.asignacion_id.data
        horario.dia_semana = form.dia_semana.data
        horario.hora_inicio = form.hora_inicio.data
        horario.hora_fin = form.hora_fin.data
        horario.aula = form.aula.data
        
        db.session.commit()
        flash('Horario actualizado correctamente.', 'success')
        return redirect(url_for('admin.listar_horarios'))
        
    return render_template('admin/horarios/editar.html', form=form, horario=horario)

@admin_bp.route('/horarios/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_horario(id):
    horario = Horario.query.get_or_404(id)

  
    db.session.delete(horario)
    db.session.commit()
    flash('Horario eliminado.', 'info')
    return redirect(url_for('admin.listar_horarios'))

# ==========================================
# CRUD DE PARALELO
# ==========================================
@admin_bp.route('/paralelos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def editar_paralelo(id):
    paralelo = Paralelo.query.get_or_404(id)
    form = ParaleloForm(obj=paralelo)
    
    if form.validate_on_submit():
        paralelo.nombre = form.nombre.data
        paralelo.nivel = form.nivel.data
        paralelo.capacidad = int(form.capacidad.data)
        
        db.session.commit()
        flash('Paralelo actualizado correctamente.', 'success')
        return redirect(url_for('admin.listar_paralelos'))
        
    return render_template('admin/paralelos/editar.html', form=form, paralelo=paralelo)

@admin_bp.route('/paralelos/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('admin')
def eliminar_paralelo(id):
    paralelo = Paralelo.query.get_or_404(id)
    
    # Verificamos que no tenga estudiantes asignados antes de borrarlo
    if paralelo.estudiantes:
        flash('No se puede eliminar el paralelo porque tiene estudiantes inscritos.', 'danger')
        return redirect(url_for('admin.listar_paralelos'))
        
    db.session.delete(paralelo)
    db.session.commit()
    flash('Paralelo eliminado del sistema.', 'info')
    return redirect(url_for('admin.listar_paralelos'))



