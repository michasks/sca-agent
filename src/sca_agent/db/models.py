from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from sca_agent.db.base import Base


class RepositoryEntity(Base):
    """Repository being tracked by the scanning agent."""

    __tablename__ = "repository"

    url: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, unique=False, nullable=False)
    project: Mapped[str] = mapped_column(Text, unique=False, nullable=False)
    build_tool: Mapped[str] = mapped_column(
        Text, server_default="'auto'", nullable=False, init=False
    )

    branches: Mapped[list[BranchEntity]] = relationship(
        back_populates="repository", cascade="all, delete-orphan", init=False
    )

    __table_args__ = (
        CheckConstraint(
            build_tool.in_(["maven", "gradle", "auto"]),
            name="ck_repository_build_tool",
        ),
    )


class BranchEntity(Base):
    """Branch of a repository to monitor for scans."""

    __tablename__ = "branch"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    is_monitored: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true", init=False
    )

    is_fetched: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false", init=False
    )

    repository_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("repository.id"))
    repository: Mapped[RepositoryEntity] = relationship(
        back_populates="branches",
        init=False,
        lazy="joined"
    )

    __table_args__ = (UniqueConstraint("repository_id", "name"),)

    scan_settings: Mapped[BranchScanSettingsEntity | None] = relationship(
        back_populates="branch", cascade="all, delete-orphan", lazy="joined", init=False
    )


class BranchScanSettingsEntity(Base):
    """Cron schedule and validation state for a branch."""

    __tablename__ = "branch_scan_settings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("branch.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    cron: Mapped[str] = mapped_column(Text, nullable=False)
    last_scan: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true", init=False
    )
    validation_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    branch: Mapped[BranchEntity] = relationship(back_populates="scan_settings", init=False)


class BranchScanResultEntity(Base):
    """History of scan executions for a branch."""

    __tablename__ = "branch_scan_results"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("branch.id", ondelete="CASCADE"),
        nullable=False,
    )
    committed_hash: Mapped[str] = mapped_column(Text, nullable=False)
    scan_status: Mapped[str] = mapped_column(
        Text, nullable=False
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    vulnerabilities_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default="0",
        init=False,
    )

    # Relationship to the parent branch
    branch: Mapped[BranchEntity] = relationship(init=False)
