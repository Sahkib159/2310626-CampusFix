"""add staff assignment to service requests

Revision ID: 453e57708a54
Revises: e4620a8de715
Create Date: 2026-11-19 10:47:37.313350
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "453e57708a54"
down_revision: Union[str, Sequence[str], None] = "e4620a8de715"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _inspector():
    return sa.inspect(op.get_bind())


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
    if not _has_column("service_requests", "assigned_to"):
        op.add_column(
            "service_requests",
            sa.Column("assigned_to", sa.Uuid(), nullable=True),
        )

    if not _has_index(
        "service_requests",
        "ix_service_requests_assigned_to",
    ):
        op.create_index(
            "ix_service_requests_assigned_to",
            "service_requests",
            ["assigned_to"],
            unique=False,
        )

    if not _has_foreign_key(
        "service_requests",
        "fk_service_requests_assigned_to_users",
    ):
        op.create_foreign_key(
            "fk_service_requests_assigned_to_users",
            "service_requests",
            "users",
            ["assigned_to"],
            ["id"],
        )


def downgrade() -> None:
    if _has_foreign_key(
        "service_requests",
        "fk_service_requests_assigned_to_users",
    ):
        op.drop_constraint(
            "fk_service_requests_assigned_to_users",
            "service_requests",
            type_="foreignkey",
        )

    if _has_index(
        "service_requests",
        "ix_service_requests_assigned_to",
    ):
        op.drop_index(
            "ix_service_requests_assigned_to",
            table_name="service_requests",
        )

    if _has_column("service_requests", "assigned_to"):
        op.drop_column("service_requests", "assigned_to")
