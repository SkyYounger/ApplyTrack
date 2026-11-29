"""initial database baseline

Revision ID: c48f18f14b0d
Revises:
Create Date: 2026-11-28 18:17:56.273133

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c48f18f14b0d"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("company", sa.String(), nullable=True),
        sa.Column("job_title", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=True),
        sa.Column("salary", sa.String(), nullable=True),
        sa.Column("location", sa.String(), nullable=True),
        sa.Column("date_applied", sa.String(), nullable=True),
        sa.Column("job_link", sa.String(), nullable=True),
        sa.Column("notes", sa.String(), nullable=True),
        sa.Column("interview_date", sa.Date(), nullable=True),
        sa.Column("follow_up_date", sa.Date(), nullable=True),
        sa.Column(
            "follow_up_completed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_applications_id",
        "applications",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_table("applications")
