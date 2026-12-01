"""Agregada tabla de ponderaciones y actualizada calificaciones

Revision ID: f9d6112ded05
Revises: c5e3e1e6bb56
Create Date: 2026-11-30 20:06:20.940889

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f9d6112ded05'
down_revision = 'c5e3e1e6bb56'
branch_labels = None
depends_on = None

def upgrade():
    # 1. Creamos la tabla de ponderaciones
    op.create_table('ponderaciones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('asignacion_id', sa.Integer(), nullable=False),
        sa.Column('nombre_evaluacion', sa.String(length=100), nullable=False),
        sa.Column('porcentaje', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['asignacion_id'], ['asignaciones.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # 2. Si la tabla 'calificaciones' ya existe (creada por la migración anterior), la eliminamos
    op.execute('DROP TABLE IF EXISTS calificaciones CASCADE')
    
    # 3. Creamos la nueva tabla 'calificaciones' con el esquema actualizado
    op.create_table('calificaciones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('estudiante_id', sa.Integer(), nullable=False),
        sa.Column('ponderacion_id', sa.Integer(), nullable=False),
        sa.Column('nota', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['estudiante_id'], ['estudiantes.id'], ),
        sa.ForeignKeyConstraint(['ponderacion_id'], ['ponderaciones.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    op.drop_table('calificaciones')
    op.drop_table('ponderaciones')