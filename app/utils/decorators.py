from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def role_required(*roles):
    """
    Decorador para restringir el acceso a ciertas rutas según el rol.
    Uso: @role_required('admin') o @role_required('admin', 'docente')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Si no ha iniciado sesión, lo mandamos al login
            if not current_user.is_authenticated:
                flash('Debes iniciar sesión para acceder a esta página.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Si su rol no está en la lista permitida, error 403
            if current_user.rol.nombre not in roles:
                abort(403)
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator