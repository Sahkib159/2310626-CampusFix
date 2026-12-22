
"""add user ban management fields

Revision ID: e107d54424dd
Revises: b2c8a1e94d10
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e107d54424dd"
down_revision: Union[str, Sequence[str], None] = "b2c8a1e94d10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if not inspector.has_table("users"):
        raise RuntimeError("Cannot add user ban fields: users table is missing")
    columns = {c["name"] for c in inspector.get_columns("users")}
    additions = (
        ("is_banned", sa.Boolean(), False, sa.text("false")),
        ("ban_reason", sa.String(length=500), True, None),
        ("banned_at", sa.DateTime(timezone=True), True, None),
        ("banned_by", sa.Uuid(), True, None),
    )
    for name, column_type, nullable, default in additions:
        if name not in columns:
            op.add_column("users", sa.Column(name, column_type, nullable=nullable, server_default=default))
    inspector = sa.inspect(bind)
    has_fk = any(fk["constrained_columns"] == ["banned_by"] and fk["referred_table"] == "users" and fk["referred_columns"] == ["id"] for fk in inspector.get_foreign_keys("users"))
    if not has_fk and "banned_by" in {c["name"] for c in inspector.get_columns("users")}:
        op.create_foreign_key("fk_users_banned_by_users", "users", "users", ["banned_by"], ["id"], ondelete="SET NULL")


def downgrade() -> None:
    op.drop_constraint(
        "fk_users_banned_by_users",
        "users",
        type_="foreignkey",
    )

    op.drop_column("users", "banned_by")
    op.drop_column("users", "banned_at")
    op.drop_column("users", "ban_reason")
    op.drop_column("users", "is_banned")
