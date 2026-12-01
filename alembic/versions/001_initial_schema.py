"""Add repository and branch tables.

Revision ID: 001
Create Date: 2026-10-10
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create ENUM type, repositories table, branches table."""

    op.create_table(
        'repository',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('project', sa.Text(), nullable=False),
        sa.Column('url', sa.Text(), nullable=False),
        sa.Column(
            'build_tool',
            sa.Enum('maven', 'gradle', 'auto', name='build_tool_type'),
            server_default='auto',
            nullable=False,
        ),
        sa.Column(
            'is_enabled',
            sa.Boolean(),
            server_default="true",
            nullable=False,
        ),
        sa.Column('team_owner', sa.Text(), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "build_tool IN ('maven', 'gradle', 'auto')",
            name="ck_repository_build_tool",
        ),
        sa.PrimaryKeyConstraint('id', name='pk_repository'),
        sa.UniqueConstraint('name', name='uq_repository_name'),
    )

    op.create_table(
        'branch',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('repository_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column(
            'is_monitored',
            sa.Boolean(),
            server_default="true",
            nullable=False,
        ),
        sa.Column(
            'is_fetched',
            sa.Boolean(),
            server_default="false",
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ['repository_id'],
            ['repository.id'],
            name='fk_branch_repository_id',
            ondelete="CASCADE",
        ),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint('id', name='pk_branch'),
        sa.UniqueConstraint('repository_id', 'name', name='uq_branch_per_repo'),
    )


def downgrade() -> None:
    """Drop tables and ENUM type in reverse order."""
    op.drop_table('branch')
    op.drop_table('repository')
    op.execute("DROP TYPE build_tool_type")
