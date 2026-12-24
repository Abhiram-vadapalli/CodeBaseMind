from sqlalchemy import (
    Column,
    String,
    ForeignKey,
    DateTime,
    func
)

from backend.database.connection import Base
from backend.database.models import User


class RepositoryOwnership(Base):

    __tablename__ = "repository_ownership"

    repository_id = Column(
        String(37),
        primary_key=True
    )

    user_id = Column(
        User.__table__.c.id.type.copy(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )