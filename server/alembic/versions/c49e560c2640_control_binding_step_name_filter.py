"""Add nullable step-name filter overrides to control bindings."""

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY

from alembic import op

revision = "c49e560c2640"
down_revision = "d7e4a9b2c6f1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("control_bindings", sa.Column("step_names", ARRAY(sa.Text()), nullable=True))
    op.add_column("control_bindings", sa.Column("step_name_regex", sa.Text(), nullable=True))
    op.create_check_constraint(
        "ck_control_bindings_step_name_filter",
        "control_bindings",
        "step_names IS NULL OR step_name_regex IS NULL",
        postgresql_not_valid=True,
    )


def downgrade() -> None:
    op.drop_constraint("ck_control_bindings_step_name_filter", "control_bindings", type_="check")
    op.drop_column("control_bindings", "step_name_regex")
    op.drop_column("control_bindings", "step_names")
