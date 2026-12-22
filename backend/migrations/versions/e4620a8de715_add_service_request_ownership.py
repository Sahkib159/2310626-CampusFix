"""add service request ownership

Revision ID: e4620a8de715
Revises: 8af42c02f938
Create Date: 2026-11-19 09:56:00.546096

This revision also bootstraps the base service_requests table when running the
migration chain against a fresh database. Earlier deployments could have had
the table created by SQLModel metadata.create_all during application startup.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e4620a8de715"
down_revision: Union[str, Sequence[str], None] = "8af42c02f938"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _inspector():
    return sa.inspect(op.get_bind())


def _has_table(name: str) -> bool:
    return _inspector().has_table(name)


def _has_column(table: str, column: str) -> bool:
    return any(
        item["name"] == column
        for item in _inspector().get_columns(table)
    )


def _has_index(table: str, name: str) -> bool:
    return any(
        item["name"] == name
        for item in _inspector().get_indexes(table)
    )


def _has_foreign_key(table: str, name: str) -> bool:
    return any(
        item.get("name") == name
        for item in _inspector().get_foreign_keys(table)
    )


def upgrade() -> None:
    # The original empty baseline did not create service_requests. Create the
    # table here so a fresh database can run the complete Alembic chain.
    if not _has_table("service_requests"):
        op.create_table(
            "service_requests",
            sa.Column(
                "id",
                sa.BigInteger().with_variant(sa.Integer(), "sqlite"),
                primary_key=True,
                autoincrement=True,
                nullable=False,
            ),
            sa.Column("title", sa.String(length=150), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("category", sa.String(length=100), nullable=False),
            sa.Column(
                "status",
                sa.String(length=30),
                nullable=False,
                server_default=sa.text("'pending'"),
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("user_id", sa.Uuid(), nullable=True),
            sa.ForeignKeyConstraint(
                ["user_id"],
                ["users.id"],
                name="fk_service_requests_user_id_users",
            ),
        )
    else:
        if not _has_column("service_requests", "user_id"):
            op.add_column(
                "service_requests",
                sa.Column("user_id", sa.Uuid(), nullable=True),
            )

        if not _has_foreign_key(
            "service_requests",
            "fk_service_requests_user_id_users",
        ):
            op.create_foreign_key(
                "fk_service_requests_user_id_users",
                "service_requests",
                "users",
                ["user_id"],
                ["id"],
            )

    if not _has_index("service_requests", "ix_service_requests_user_id"):
        op.create_index(
            "ix_service_requests_user_id",
            "service_requests",
            ["user_id"],
            unique=False,
        )


def downgrade() -> None:
    # Do not drop the service_requests table here: it may pre-date this
    # migration in databases where it was created by the application.
    if _has_index("service_requests", "ix_service_requests_user_id"):
        op.drop_index(
            "ix_service_requests_user_id",
            table_name="service_requests",
        )

    if _has_foreign_key(
        "service_requests",
        "fk_service_requests_user_id_users",
    ):
        op.drop_constraint(
            "fk_service_requests_user_id_users",
            "service_requests",
            type_="foreignkey",
        )

    if _has_column("service_requests", "user_id"):
        op.drop_column("service_requests", "user_id")
