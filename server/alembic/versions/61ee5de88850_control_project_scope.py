"""Add organization and project scope storage for controls."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "61ee5de88850"
down_revision = "d7e4a9b2c6f1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "controls",
        sa.Column("is_global", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "controls",
        sa.Column("sharing_version", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.add_column("control_bindings", sa.Column("project_id", postgresql.UUID(), nullable=True))
    op.create_table(
        "controls_projects",
        sa.Column("namespace_key", sa.String(length=255), nullable=False),
        sa.Column("control_id", sa.Integer(), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.PrimaryKeyConstraint("namespace_key", "control_id", "project_id"),
        sa.ForeignKeyConstraint(
            ["namespace_key", "control_id"],
            ["controls.namespace_key", "controls.id"],
            name="controls_projects_control_fkey",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_controls_projects_namespace_project",
        "controls_projects",
        ["namespace_key", "project_id"],
    )


def downgrade() -> None:
    # Older servers interpret every active control as organization-wide.
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM controls WHERE NOT is_global) THEN
                RAISE EXCEPTION 'Cannot drop control scope while project-scoped controls exist';
            END IF;
        END;
        $$;
        """
    )
    op.drop_table("controls_projects")
    op.drop_column("control_bindings", "project_id")
    op.drop_column("controls", "sharing_version")
    op.drop_column("controls", "is_global")
