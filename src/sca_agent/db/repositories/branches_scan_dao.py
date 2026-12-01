"""Branch service — CRUD operations for the branch table."""

from fastapi import Depends
from sqlalchemy import select, ScalarResult
from sqlalchemy.orm import Session
import uuid

from sca_agent.db.models import BranchEntity, RepositoryEntity, BranchScanResultEntity
from sca_agent.db.repositories.exceptions import BranchAlreadyExistsError
from sca_agent.controller.schemas.dto import BranchDto, RepositoryDto

from sca_agent.db.session import obtain_db_session


def createBranchService(session: Session = Depends(obtain_db_session)):
    return BranchScanDaoService(session)


class BranchScanDaoService:
    """Service for creating, reading, updating branch scans of a repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_last_scans(self, branch_ids: list[uuid.UUID]) -> ScalarResult[BranchScanResultEntity]:
        stmt = (
            select(BranchScanResultEntity)
            .where(BranchScanResultEntity.branch_id.in_(branch_ids))
            .distinct(BranchScanResultEntity.branch_id)
            .order_by(
                BranchScanResultEntity.branch_id,
                BranchScanResultEntity.created_at
            )
        )

        return self.session.scalars(stmt)

    def create_scan(self, repository_id: uuid.UUID, branch_name: str) -> BranchDto:
        """Add a new branch linked to an existing repository.

        Raises ``BranchAlreadyExistsError`` if the branch name already exists
        under this repository.
        """
        # Validate that the referenced repository actually exists
        repository_entity = self.session.get(RepositoryEntity, repository_id)
        branch_entity = self.session.get(BranchEntity, repository_id)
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
