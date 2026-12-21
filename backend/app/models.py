
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text
)

from app.database import Base


class Issue(Base):
    __tablename__ = "issues"

    # Unique issue identifier
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Issue information
    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    # Machine learning prediction
    category = Column(
        String(100),
        nullable=True
    )

    confidence = Column(
        Float,
        nullable=True
    )

    # Issue priority
    priority = Column(
        String(20),
        nullable=False,
        default="Medium"
    )

    # Issue workflow status
    status = Column(
        String(30),
        nullable=False,
        default="Open"
    )

    # Timezone-aware UTC creation timestamp
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
