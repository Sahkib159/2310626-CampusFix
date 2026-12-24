"""add authentication tables

Revision ID: 8af42c02f938
Revises: d1a0b3b1ed22
Create Date: 2026-11-18 20:15:24.967240
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


revision: str = "8af42c02f938"
down_revision: Union[str, Sequence[str], None] = "d1a0b3b1ed22"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create authentication tables when they do not already exist."""

    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Uuid(), nullable=False),
            sa.Column(
                "email",
                sqlmodel.sql.sqltypes.AutoString(length=255),
                nullable=False,
            ),
            sa.Column(
                "name",
                sqlmodel.sql.sqltypes.AutoString(length=150),
                nullable=False,
            ),
            sa.Column(
                "password_hash",
                sqlmodel.sql.sqltypes.AutoString(length=255),
                nullable=False,
            ),
            sa.Column(
                "role",
                sqlmodel.sql.sqltypes.AutoString(length=20),
                nullable=False,
            ),
            sa.Column(
                "created_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=False,
            ),
            sa.PrimaryKeyConstraint("id"),
        )

    inspector = sa.inspect(bind)
    if inspector.has_table("users"):
        user_columns = {column["name"] for column in inspector.get_columns("users")}
        user_indexes = {index["name"] for index in inspector.get_indexes("users")}
        if "email" in user_columns and op.f("ix_users_email") not in user_indexes:
            op.create_index(
                op.f("ix_users_email"),
                "users",
                ["email"],
                unique=True,
            )

    inspector = sa.inspect(bind)
    if not inspector.has_table("refresh_sessions"):
        op.create_table(
            "refresh_sessions",
            sa.Column("id", sa.Uuid(), nullable=False),
            sa.Column("user_id", sa.Uuid(), nullable=False),
            sa.Column("family_id", sa.Uuid(), nullable=False),
            sa.Column(
                "token_hash",
                sqlmodel.sql.sqltypes.AutoString(length=255),
                nullable=False,
            ),
            sa.Column(
                "expires_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=False,
            ),
            sa.Column(
                "revoked_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=True,
            ),
            sa.Column(
                "created_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["user_id"],
                ["users.id"],
                ondelete="CASCADE",
            ),
            sa.PrimaryKeyConstraint("id"),
        )

    inspector = sa.inspect(bind)
    if inspector.has_table("refresh_sessions"):
        session_columns = {
            column["name"] for column in inspector.get_columns("refresh_sessions")
        }
        session_indexes = {
            index["name"] for index in inspector.get_indexes("refresh_sessions")
        }
        for column, unique in (
            ("family_id", False),
            ("token_hash", True),
            ("user_id", False),
        ):
            index_name = op.f(f"ix_refresh_sessions_{column}")
            if column in session_columns and index_name not in session_indexes:
                op.create_index(
                    index_name,
                    "refresh_sessions",
                    [column],
                    unique=unique,
                )


def downgrade() -> None:
    # Bootstrap-aware schema may predate Alembic. Preserve existing data and
    # columns rather than guessing which objects this revision created.
    pass
