"""add manager_id and assignee_id fields

Revision ID: 002
Revises: 001
Create Date: 2026-05-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'employees',
        sa.Column('manager_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True)
    )
    op.add_column(
        'handover_tasks',
        sa.Column('assignee_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True)
    )
    op.create_index(
        op.f('ix_employees_manager_id'),
        'employees',
        ['manager_id'],
        unique=False
    )
    op.create_index(
        op.f('ix_handover_tasks_assignee_id'),
        'handover_tasks',
        ['assignee_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f('ix_handover_tasks_assignee_id'), table_name='handover_tasks')
    op.drop_index(op.f('ix_employees_manager_id'), table_name='employees')
    op.drop_column('handover_tasks', 'assignee_id')
    op.drop_column('employees', 'manager_id')
