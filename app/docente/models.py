from app.extensions import db

class Docente(db.Model):
    __tablename__ = 'docentes'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False, unique=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    carnet_identidad = db.Column(db.String(20), unique=True, nullable=False)
    especialidad = db.Column(db.String(100))
    telefono = db.Column(db.String(20))

    usuario = db.relationship('Usuario', back_populates='docente')
    asignaciones = db.relationship('Asignacion', back_populates='docente', lazy=True)