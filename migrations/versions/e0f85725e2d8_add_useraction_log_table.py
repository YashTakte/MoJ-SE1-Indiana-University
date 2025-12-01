"""Add UserAction log table

Revision ID: e0f85725e2d8
Revises: bc7a814f4e78
Create Date: 2025-11-17 11:48:06.647831

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "e0f85725e2d8"
down_revision = "bc7a814f4e78"
branch_labels = None
depends_on = None


def upgrade():
    """Create the user_action audit-log table."""
    op.create_table(
        "user_action",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id")),
        sa.Column("action_type", sa.String(length=64), nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("target_type", sa.String(length=64), nullable=True),
        sa.Column("target_id", sa.Integer(), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
    )

    # Optional but nice: index by timestamp for faster history queries
    op.create_index(
        "ix_user_action_timestamp",
        "user_action",
        ["timestamp"],
        unique=False,
    )


def downgrade():
    """Drop the user_action table (reverse of upgrade)."""
    op.drop_index("ix_user_action_timestamp", table_name="user_action")
    op.drop_table("user_action")
