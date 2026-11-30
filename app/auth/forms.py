from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo 

class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(message="El usuario es obligatorio.")])
    password = PasswordField('Contraseña', validators=[DataRequired(message="La contraseña es obligatoria.")])
    submit = SubmitField('Iniciar Sesión')

class CambiarPasswordForm(FlaskForm):
    password_actual = PasswordField('Contraseña Actual', validators=[DataRequired()])
    nueva_password = PasswordField('Nueva Contraseña', validators=[
        DataRequired(), 
        Length(min=6, message="La contraseña debe tener al menos 6 caracteres.")
    ])
    confirmar_password = PasswordField('Confirmar Nueva Contraseña', validators=[
        DataRequired(), 
        EqualTo('nueva_password', message="Las contraseñas deben coincidir.")
    ])
    submit = SubmitField('Cambiar Contraseña')
