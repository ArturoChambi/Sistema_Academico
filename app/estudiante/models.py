from app.extensions import db

class Estudiante(db.Model):
    __tablename__ = 'estudiantes'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False, unique=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    carnet_identidad = db.Column(db.String(20), unique=True, nullable=False)
    fecha_nacimiento = db.Column(db.Date)
    paralelo_id = db.Column(db.Integer, db.ForeignKey('paralelos.id'), nullable=True)

    usuario = db.relationship('Usuario', back_populates='estudiante')
    paralelo = db.relationship('Paralelo', back_populates='estudiantes')
    inscripciones = db.relationship('Inscripcion', back_populates='estudiante', lazy=True)

class Asistencia(db.Model):
    __tablename__ = 'asistencias'
    id = db.Column(db.Integer, primary_key=True)
    inscripcion_id = db.Column(db.Integer, db.ForeignKey('inscripciones.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    estado = db.Column(db.String(20), nullable=False) # Presente, Ausente, Tarde

    inscripcion = db.relationship('Inscripcion', back_populates='asistencias')