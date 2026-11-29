from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.admin import admin_bp
# AQUÍ ESTÁ LA CORRECCIÓN: Agregamos ParaleloForm
from app.admin.forms import EstudianteForm, ParaleloForm 
from app.utils.decorators import role_required
from app.extensions import db
from app.estudiante.models import Estudiante
from app.auth.models import Usuario, Rol
from app.admin.models import Paralelo
from app.admin.forms import EstudianteForm, ParaleloForm, DocenteForm
from app.docente.models import Docente
from app.admin.forms import EstudianteForm, ParaleloForm, DocenteForm, MateriaForm
from app.admin.models import Paralelo, Materia 

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
   
    total_estudiantes = Estudiante.query.count()
    total_paralelos = Paralelo.query.count()
    total_docentes = Docente.query.count()
    total_materias = Materia.query.count()
    
    return render_template('admin/dashboard.html', 
                           total_estudiantes=total_estudiantes,
                           total_paralelos=total_paralelos,
                           total_docentes=total_docentes,
                           total_materias=total_materias)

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

@admin_bp.route('/docentes')
@login_required
@role_required('admin')
def listar_docentes():
    docentes = Docente.query.all()
    return render_template('admin/docentes/listar.html', docentes=docentes)

@admin_bp.route('/docentes/crear', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def crear_docente():
    form = DocenteForm()
    if form.validate_on_submit():
        # 1. Verificar que el username (carnet) no exista
        if Usuario.query.filter_by(username=form.carnet_identidad.data).first():
            flash('Ya existe un usuario con ese Carnet de Identidad.', 'danger')
            return render_template('admin/docentes/crear.html', form=form)
            
        # 2. Crear el Usuario con rol docente
        rol_docente = Rol.query.filter_by(nombre='docente').first()
        nuevo_usuario = Usuario(username=form.carnet_identidad.data, rol_id=rol_docente.id)
        nuevo_usuario.set_password(form.carnet_identidad.data) # Contraseña = carnet
        db.session.add(nuevo_usuario)
        db.session.flush() # Para obtener el ID
        
        # 3. Crear el registro del Docente
        nuevo_docente = Docente(
            usuario_id=nuevo_usuario.id,
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            carnet_identidad=form.carnet_identidad.data,
            especialidad=form.especialidad.data,
            telefono=form.telefono.data
        )
        
        db.session.add(nuevo_docente)
        db.session.commit()
        
        flash('Docente registrado exitosamente.', 'success')
        return redirect(url_for('admin.listar_docentes'))
        
    return render_template('admin/docentes/crear.html', form=form)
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