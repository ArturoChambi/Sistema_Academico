from flask_wtf import FlaskForm
from wtforms import SelectField, FloatField, StringField, SubmitField, FieldList, FormField
from wtforms.validators import DataRequired, NumberRange, Optional
class CalificacionForm(FlaskForm):
    estudiante_id = SelectField('Estudiante', coerce=int, validators=[DataRequired()])
    ponderacion_id = SelectField('Evaluación (Ponderación)', coerce=int, validators=[DataRequired()])
    nota = FloatField('Nota (0 a 100)', validators=[
        DataRequired(), 
        NumberRange(min=0, max=100, message="La nota debe estar entre 0 y 100.")
    ])
    submit = SubmitField('Guardar Nota')
class EvaluacionItemForm(FlaskForm):
    class Meta:
        csrf = False # Desactivamos el CSRF dentro del subformulario, se maneja en el padre

    nombre_evaluacion = StringField('Nombre', validators=[Optional()])
    porcentaje = FloatField('Porcentaje', validators=[Optional(), NumberRange(min=0, max=100)])

class PonderacionForm(FlaskForm):
    asignacion_id = SelectField('Materia / Curso', coerce=int, validators=[DataRequired()])
    evaluaciones = FieldList(FormField(EvaluacionItemForm), min_entries=1) # Permitirá agregar dinámicamente
    submit = SubmitField('Guardar Ponderaciones')
