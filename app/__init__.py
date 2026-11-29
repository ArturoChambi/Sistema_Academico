import os
from flask import Flask
from app.config import config
from app.extensions import db, migrate, login_manager, csrf

def create_app(config_name=None):
    """Fábrica de aplicaciones."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    # Asegurar que la carpeta instance exista (para SQLite local o archivos temporales)
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Inicializar extensiones con la app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # ---------------------------------------------------------
    # Registrar Blueprints
    # ---------------------------------------------------------
    # (Los importamos aquí adentro para evitar importaciones circulares)
    from app.main import main_bp
    from app.auth import auth_bp
    from app.admin import admin_bp
    from app.docente import docente_bp
    from app.estudiante import estudiante_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(docente_bp, url_prefix='/docente')
    app.register_blueprint(estudiante_bp, url_prefix='/estudiante')

    # ---------------------------------------------------------
    # Manejo de errores (opcional, pero recomendado)
    # ---------------------------------------------------------
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(403)
    def forbidden_error(error):
        from flask import render_template
        return render_template('errors/403.html'), 403
    
    with app.app_context():
        from app.auth import models as auth_models
        from app.admin import models as admin_models
        from app.docente import models as docente_models
        from app.estudiante import models as estudiante_models
        
     # Registrar comandos personalizados de CLI
    from app.commands import register_commands
    register_commands(app)

    return app