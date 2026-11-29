from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Optional

class EstudianteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    carnet_identidad = StringField('Carnet de Identidad', validators=[DataRequired(), Length(max=20)])
    fecha_nacimiento = DateField('Fecha de Nacimiento', validators=[DataRequired()])
    
    # El paralelo se selecciona de una lista (se llenará dinámicamente en la ruta)
    paralelo_id = SelectField('Paralelo', coerce=int, validators=[Optional()])
    
    submit = SubmitField('Guardar Estudiante')
class ParaleloForm(FlaskForm):
    nombre = StringField('Nombre del Paralelo (Ej: 1ro A)', validators=[DataRequired(), Length(max=50)])
    nivel = StringField('Nivel (Ej: Primaria, Secundaria)', validators=[DataRequired(), Length(max=50)])
    capacidad = StringField('Capacidad (Número de estudiantes)', validators=[DataRequired()])
    submit = SubmitField('Guardar Paralelo')

class DocenteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    carnet_identidad = StringField('Carnet de Identidad', validators=[DataRequired(), Length(max=20)])
    especialidad = StringField('Especialidad (Ej: Matemáticas)', validators=[Optional(), Length(max=100)])
    telefono = StringField('Teléfono', validators=[Optional(), Length(max=20)])
    
    submit = SubmitField('Guardar Docente')

class MateriaForm(FlaskForm):
    nombre = StringField('Nombre de la Materia', validators=[DataRequired(), Length(max=100)])
    codigo = StringField('Código (Único)', validators=[DataRequired(), Length(max=20)])
    descripcion = StringField('Descripción breve', validators=[Optional()])
    
    submit = SubmitField('Guardar Materia')

class AsignacionForm(FlaskForm):
    docente_id = SelectField('Docente', coerce=int, validators=[DataRequired()])
    materia_id = SelectField('Materia', coerce=int, validators=[DataRequired()])
    paralelo_id = SelectField('Paralelo', coerce=int, validators=[DataRequired()])
    
    submit = SubmitField('Guardar Asignación')