from flask_wtf import FlaskForm
from wtforms import SelectField, FloatField, StringField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional

class CalificacionForm(FlaskForm):
    estudiante_id = SelectField('Estudiante', coerce=int, validators=[DataRequired()])
    materia_id = SelectField('Materia', coerce=int, validators=[DataRequired()])
    nota = FloatField('Nota (0 a 100)', validators=[
        DataRequired(), 
        NumberRange(min=0, max=100, message="La nota debe estar entre 0 y 100.")
    ])
    observacion = StringField('Observación (Opcional)', validators=[Optional()])
    submit = SubmitField('Guardar Calificación')
class PonderacionForm(FlaskForm):
    asignacion_id = SelectField('Materia / Curso', coerce=int, validators=[DataRequired()])
    eval1_nombre = StringField('Evaluación 1 (Nombre)', validators=[Optional()])
    eval1_porcentaje = FloatField('Porcentaje 1', validators=[Optional(), NumberRange(min=0, max=100)])
    
    eval2_nombre = StringField('Evaluación 2 (Nombre)', validators=[Optional()])
    eval2_porcentaje = FloatField('Porcentaje 2', validators=[Optional(), NumberRange(min=0, max=100)])
    
    eval3_nombre = StringField('Evaluación 3 (Nombre)', validators=[Optional()])
    eval3_porcentaje = FloatField('Porcentaje 3', validators=[Optional(), NumberRange(min=0, max=100)])
    
    eval4_nombre = StringField('Evaluación 4 (Nombre)', validators=[Optional()])
    eval4_porcentaje = FloatField('Porcentaje 4', validators=[Optional(), NumberRange(min=0, max=100)])
    
    submit = SubmitField('Guardar Ponderaciones')