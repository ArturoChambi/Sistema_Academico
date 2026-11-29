from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import auth_bp
from app.auth.forms import LoginForm
from app.auth.models import Usuario

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Si el usuario ya está autenticado, lo redirigimos según su rol
    if current_user.is_authenticated:
        return redirect_by_role(current_user.rol.nombre)

    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(username=form.username.data).first()
        
        if usuario is None or not usuario.check_password(form.password.data):
            flash('Usuario o contraseña incorrectos.', 'danger')
            return redirect(url_for('auth.login'))
        
        if not usuario.activo:
            flash('Esta cuenta está desactivada.', 'warning')
            return redirect(url_for('auth.login'))

        login_user(usuario)
        flash(f'Bienvenido, {usuario.username}!', 'success')
        
        # Redirigir a la página que intentaba acceder o a su panel
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect_by_role(usuario.rol.nombre)

    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('auth.login'))

def redirect_by_role(rol_nombre):
    """Redirige al panel correspondiente según el rol."""
    if rol_nombre == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif rol_nombre == 'docente':
        return redirect(url_for('docente.dashboard'))
    elif rol_nombre == 'estudiante':
        return redirect(url_for('estudiante.dashboard'))
    return redirect(url_for('main.index'))