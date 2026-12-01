"""Branch service — CRUD operations for the branch table."""
from __future__ import annotations

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
import uuid

from sca_agent.db.models import BranchEntity, RepositoryEntity
from sca_agent.db.repositories.exceptions import BranchAlreadyExistsError
from sca_agent.controller.schemas.dto import BranchDto, RepositoryDto
from .exceptions import EntityNotFoundError
from sca_agent.db.session import obtain_db_session


def createBranchService(session: Session = Depends(obtain_db_session)):
    return BranchDaoService(session)


class BranchDaoService:
    """Service for creating, reading, updating branches of a repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add_branch(self, repository_id: uuid.UUID, branch_name: str) -> BranchDto:
        """Add a new branch linked to an existing repository.

        Raises ``BranchAlreadyExistsError`` if the branch name already exists
        under this repository.
        """
        # Validate that the referenced repository actually exists
        self.session.get(RepositoryEntity, repository_id)
        branch = BranchEntity(repository_id=repository_id, name=branch_name)
        self.session.add(branch)
        try:
            self.session.flush()
        except Exception as exc:
            # UNIQUE(repo_id, branch_name) constraint violation → wrap error
            msg = getattr(exc, "orig", None) or str(exc)
            if "uq_branch_per_repo" in str(msg) or "UNIQUE constraint" in str(msg):
                raise BranchAlreadyExistsError(
                    f"Branch {branch_name!r} already exists for repo {repository_id}"
                ) from exc
            raise
        return BranchDto(
            id=branch.id,
            name=branch.name,
            repository_dto=RepositoryDto(
                id=branch.repository.id,
                name=branch.repository.name,
                url=branch.repository.url
            )
        )

    def list_by_repository(
            self,
            repository_id,
    ) -> list[BranchDto]:
        """Return all branches for a repository, ordered by branch_name."""
        result = self.session.execute(
            select(BranchEntity)
            .where(BranchEntity.repository_id == repository_id)
            .order_by(BranchEntity.name)
        )
        return [BranchDto.model_validate(entity, from_attributes=True) for entity in list(result.scalars().all())]

    def get_not_fetched(self) -> BranchEntity | None:
        """Return the oldest branch which is not fetched yet."""
        return self.session.execute(
            select(BranchEntity)
            .where(BranchEntity.is_fetched == False)
            .order_by(BranchEntity.created_at.asc())
            .limit(1)
        ).scalar()

    def mark_as_fetched(
            self,
            branch_id: uuid.UUID,
    ) -> None:
        """Return all branches for a repository, ordered by branch_name."""
        branch_entity = self.session.get(BranchEntity, branch_id)
        branch_entity.is_fetched = True

    def get_by_id(
            self,
            branch_id: uuid.UUID,
    ) -> BranchEntity:
        """Return branch entity or throw exception if not found."""
        branch_entity: BranchEntity | None = self.session.get(BranchEntity, branch_id)
        if branch_entity is None:
            raise EntityNotFoundError("BranchEntity", str(branch_id))
        return branch_entity
