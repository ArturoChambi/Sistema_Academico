import click
from flask.cli import with_appcontext
from app.extensions import db
from app.auth.models import Usuario, Rol

def register_commands(app):
    @app.cli.command("create-admin")
    @click.option('--username', prompt='Username del admin', help='Nombre de usuario para el administrador')
    @click.option('--password', prompt='Password', hide_input=True, confirmation_prompt=True, help='Contraseña del administrador')
    @with_appcontext
    def create_admin(username, password):
        """Crea los roles base y un usuario administrador."""
        
        # 1. Crear roles si no existen
        roles_nombres = ['admin', 'docente', 'estudiante']
        roles_creados = {}
        
        for nombre_rol in roles_nombres:
            rol = Rol.query.filter_by(nombre=nombre_rol).first()
            if not rol:
                rol = Rol(nombre=nombre_rol)
                db.session.add(rol)
                roles_creados[nombre_rol] = "Creado"
            else:
                roles_creados[nombre_rol] = "Ya existía"
        
        db.session.commit()
        click.echo("✔ Roles verificados/creados:")
        for r, estado in roles_creados.items():
            click.echo(f"  - {r}: {estado}")

        # 2. Crear el usuario admin
        admin_existente = Usuario.query.filter_by(username=username).first()
        if admin_existente:
            click.echo(f"⚠ El usuario '{username}' ya existe.")
            return

        rol_admin = Rol.query.filter_by(nombre='admin').first()
        nuevo_admin = Usuario(username=username, rol_id=rol_admin.id, activo=True)
        nuevo_admin.set_password(password)
        
        db.session.add(nuevo_admin)
        db.session.commit()
        
        click.echo(f"✅ Usuario administrador '{username}' creado exitosamente.")