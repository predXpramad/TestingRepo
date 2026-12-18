"""replace CLOSED status with RESOLVED

Revision ID: a4c8e2d1f9b0
Revises: 9f93e8b736d0
Create Date: 2026-12-18 06:25:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a4c8e2d1f9b0'
down_revision: Union[str, Sequence[str], None] = '9f93e8b736d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if op.get_context().dialect.name == 'postgresql':
        op.execute("ALTER TABLE tickets DROP CONSTRAINT IF EXISTS ticketstatus")
        op.execute("ALTER TABLE tickets DROP CONSTRAINT IF EXISTS ticketstatusenum")
        op.execute("ALTER TABLE tickets ALTER COLUMN status TYPE VARCHAR(20)")
        op.execute("UPDATE tickets SET status = 'RESOLVED' WHERE status = 'CLOSED'")
        op.create_check_constraint(
            'ticketstatusenum',
            'tickets',
            "status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED')",
        )
    else:
        op.execute("UPDATE tickets SET status = 'RESOLVED' WHERE status = 'CLOSED'")


def downgrade() -> None:
    if op.get_context().dialect.name == 'postgresql':
        op.execute("ALTER TABLE tickets DROP CONSTRAINT IF EXISTS ticketstatusenum")
        op.execute("UPDATE tickets SET status = 'CLOSED' WHERE status = 'RESOLVED'")
        op.execute("ALTER TABLE tickets ALTER COLUMN status TYPE VARCHAR(11)")
        op.create_check_constraint(
            'ticketstatus',
            'tickets',
            "status IN ('OPEN', 'IN_PROGRESS', 'CLOSED')",
        )
    else:
        op.execute("UPDATE tickets SET status = 'CLOSED' WHERE status = 'RESOLVED'")
