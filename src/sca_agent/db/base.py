import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Uuid,
)
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, MappedAsDataclass, mapped_column

metadata = MetaData(schema="main")


class Base(MappedAsDataclass, DeclarativeBase):
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        init=False,
        primary_key=True,
        default=uuid.uuid4(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        init=False,
        nullable=False,
        server_default="now()",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        init=False,
        server_default="now()",
        onupdate="now()",
    )
    metadata = metadata
