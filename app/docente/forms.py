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