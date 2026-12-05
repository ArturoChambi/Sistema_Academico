from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SelectField, SubmitField, TimeField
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
    # 1. Datos Personales del Docente
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    carnet_identidad = StringField('Carnet de Identidad', validators=[DataRequired(), Length(max=20)])
    especialidad = StringField('Especialidad', validators=[Optional(), Length(max=100)])
    telefono = StringField('Teléfono', validators=[Optional(), Length(max=20)])
    
    # 2. Datos de Asignación (Materia y Curso)
    materia_id = SelectField('Materia que dictará', coerce=int, validators=[Optional()])
    paralelo_id = SelectField('Paralelo / Curso', coerce=int, validators=[Optional()])
    
    # 3. Datos del Horario
    dia_semana = SelectField('Día de la Semana', choices=[
        ('', '--- Selecciona ---'),
        ('Lunes', 'Lunes'), ('Martes', 'Martes'), ('Miércoles', 'Miércoles'),
        ('Jueves', 'Jueves'), ('Viernes', 'Viernes'), ('Sábado', 'Sábado')
    ], validators=[Optional()])
    hora_inicio = TimeField('Hora de Inicio', validators=[Optional()])
    hora_fin = TimeField('Hora de Fin', validators=[Optional()])
    aula = StringField('Aula (Opcional)', validators=[Optional(), Length(max=50)])
    
    submit = SubmitField('Guardar Docente y Horario')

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
from wtforms import TimeField # Asegúrate de importar TimeField arriba junto a los otros

class HorarioForm(FlaskForm):
    asignacion_id = SelectField('Asignación (Docente - Materia - Paralelo)', coerce=int, validators=[DataRequired()])
    dia_semana = SelectField('Día de la Semana', choices=[
        ('Lunes', 'Lunes'), ('Martes', 'Martes'), ('Miércoles', 'Miércoles'),
        ('Jueves', 'Jueves'), ('Viernes', 'Viernes'), ('Sábado', 'Sábado')
    ], validators=[DataRequired()])
    hora_inicio = TimeField('Hora de Inicio', validators=[DataRequired()])
    hora_fin = TimeField('Hora de Fin', validators=[DataRequired()])
    aula = StringField('Aula (Opcional)', validators=[Optional(), Length(max=50)])
    
    submit = SubmitField('Guardar Horario')
