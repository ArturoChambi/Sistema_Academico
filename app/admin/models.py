from app.extensions import db

class Paralelo(db.Model):
    __tablename__ = 'paralelos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False) # Ej: "1ro A"
    nivel = db.Column(db.String(50)) # Ej: "Secundaria"
    capacidad = db.Column(db.Integer, default=30)

    estudiantes = db.relationship('Estudiante', back_populates='paralelo', lazy=True)
    asignaciones = db.relationship('Asignacion', back_populates='paralelo', lazy=True)

class Materia(db.Model):
    __tablename__ = 'materias'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    descripcion = db.Column(db.Text)

    asignaciones = db.relationship('Asignacion', back_populates='materia', lazy=True)
    inscripciones = db.relationship('Inscripcion', back_populates='materia', lazy=True)

class Asignacion(db.Model):
    """Relaciona qué docente dicta qué materia en qué paralelo"""
    __tablename__ = 'asignaciones'
    id = db.Column(db.Integer, primary_key=True)
    docente_id = db.Column(db.Integer, db.ForeignKey('docentes.id'), nullable=False)
    materia_id = db.Column(db.Integer, db.ForeignKey('materias.id'), nullable=False)
    paralelo_id = db.Column(db.Integer, db.ForeignKey('paralelos.id'), nullable=False)

    docente = db.relationship('Docente', back_populates='asignaciones')
    materia = db.relationship('Materia', back_populates='asignaciones')
    paralelo = db.relationship('Paralelo', back_populates='asignaciones')
    horarios = db.relationship('Horario', back_populates='asignacion', lazy=True)

class Horario(db.Model):
    __tablename__ = 'horarios'
    id = db.Column(db.Integer, primary_key=True)
    asignacion_id = db.Column(db.Integer, db.ForeignKey('asignaciones.id'), nullable=False)
    dia_semana = db.Column(db.String(15), nullable=False) # Lunes, Martes...
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    aula = db.Column(db.String(50))

    asignacion = db.relationship('Asignacion', back_populates='horarios')

class Inscripcion(db.Model):
    """Materias que cursa cada estudiante"""
    __tablename__ = 'inscripciones'
    id = db.Column(db.Integer, primary_key=True)
    estudiante_id = db.Column(db.Integer, db.ForeignKey('estudiantes.id'), nullable=False)
    materia_id = db.Column(db.Integer, db.ForeignKey('materias.id'), nullable=False)
    fecha_inscripcion = db.Column(db.Date, nullable=False)
    estado = db.Column(db.String(20), default='Activo') # Activo, Retirado

    estudiante = db.relationship('Estudiante', back_populates='inscripciones')
    materia = db.relationship('Materia', back_populates='inscripciones')
    asistencias = db.relationship('Asistencia', back_populates='inscripcion', lazy=True)

class Calificacion(db.Model):
    __tablename__ = 'calificaciones'
    id = db.Column(db.Integer, primary_key=True)
    
    # Agregamos ondelete='CASCADE' aquí:
    estudiante_id = db.Column(db.Integer, db.ForeignKey('estudiantes.id', ondelete='CASCADE'), nullable=False)
    ponderacion_id = db.Column(db.Integer, db.ForeignKey('ponderaciones.id', ondelete='CASCADE'), nullable=False)
    
    nota = db.Column(db.Float, nullable=False)
    
    estudiante = db.relationship('Estudiante', backref='calificaciones')
    # Agregamos cascade="all, delete-orphan" aquí:
    ponderacion = db.relationship('Ponderacion', backref=db.backref('calificaciones', cascade="all, delete-orphan"))
class Ponderacion(db.Model):
    __tablename__ = 'ponderaciones'
    id = db.Column(db.Integer, primary_key=True)
    
    # A qué asignación pertenece esta forma de calificar (Docente + Materia + Paralelo)
    asignacion_id = db.Column(db.Integer, db.ForeignKey('asignaciones.id'), nullable=True)
    
    nombre_evaluacion = db.Column(db.String(100), nullable=True) # Ej: "Tareas", "Examen Final"
    porcentaje = db.Column(db.Float, nullable=True) # Ej: 30.0 (significa 30%)
    
    asignacion = db.relationship('Asignacion', backref='ponderaciones')