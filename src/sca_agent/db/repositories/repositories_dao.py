"""Repository service — CRUD operations for the repository table."""

from __future__ import annotations

import uuid

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from sca_agent.db.models import RepositoryEntity
from sca_agent.db.repositories.exceptions import (
    RepositoryNameConflictError,
    RepositoryNotFoundError,
)

from sca_agent.controller.schemas.dto import RepositoryDto
from sca_agent.db.session import obtain_db_session


def createRepositoryService(session: Session = Depends(obtain_db_session)) -> RepositoryDaoService:
    return RepositoryDaoService(session=session)
    
class RepositoryDaoService:
    """Service for creating, reading, updating, and deleting repositories."""
    
    def __init__(self, session: Session):
        self.session = session

    def create(
        self,
        url: str
    ) -> RepositoryDto:
        """Create a new repository record and flush it to the database.

        Returns the created ``Repository`` ORM instance.  Timestamps are set
        at application level so the code works with any backend (PostgreSQL,
        SQLite for tests).

        Raises ``RepositoryNameConflictError`` when *name* already exists.
        """
        project_name, repo_name = parse_ssh_simple(url)
        repo: RepositoryEntity = RepositoryEntity(
            name=repo_name,
            project=project_name,
            url=url
        )
        self.session.add(repo)
        try:
            self.session.flush()
        except IntegrityError as exc:
            msg = getattr(exc.orig, "args", [str(exc)]) if exc.orig else str(exc)
            if any(
                kw in str(msg)
                for kw in ("UNIQUE", "unique", "uq_repository_name")
            ):
                raise RepositoryNameConflictError(
                    f"Repository with name {project_name!r} already exists"
                ) from exc
            raise
        return RepositoryDto(id = repo.id, name = repo.name, url = repo.url)

    def get_by_id(self, repo_id: uuid.UUID) -> RepositoryEntity:
        """Retrieve a single repository by its UUID primary key.

        Raises ``RepositoryNotFoundError`` when no match exists.
        """
        repo = self.session.get(RepositoryEntity, repo_id)
        if repo is None:
            raise RepositoryNotFoundError(f"Repository {repo_id!r} not found")
        return repo

    def get_by_name(self, name: str) -> RepositoryEntity:
        """Retrieve a single repository by its unique ``name`` field.

        Raises ``RepositoryNotFoundError`` when no match exists.
        """
        result = self.session.execute(select(RepositoryEntity).where(RepositoryEntity.name == name))
        repo = result.scalar_one_or_none()
        if repo is None:
            raise RepositoryNotFoundError(f"Repository with name {name!r} not found")
        return repo

    def update(
        self,
        repo_id: uuid.UUID,
        updates: dict,
    ) -> RepositoryEntity:
        """Apply a partial update on an existing repository.

        Only fields present in *updates* are modified; ``None`` values are
        silently skipped so callers can omit unchanged columns.
        """
        repo = self.session.get(RepositoryEntity, repo_id)
        if repo is None:
            raise RepositoryNotFoundError(f"Repository {repo_id!r} not found")
        for key, value in updates.items():
            if hasattr(repo, key) and value is not None:
                setattr(repo, key, value)
        self.session.flush()
        return repo

    def delete(self, session: Session, repo_id: uuid.UUID) -> None:
        """Delete a repository (and cascade-delete its branches).

        No-op when the repository does not exist.
        """
        repo = session.get(RepositoryEntity, repo_id)
        if repo is not None:
            session.delete(repo)
            session.flush()

    def list_all(
        self
    ) -> list[RepositoryDto]:
        """Return all repositories, optionally filtered by ``is_enabled``."""
        stmt = select(RepositoryEntity)
        rs: list[RepositoryEntity] = list(self.session.execute(stmt).scalars().all())
        return [RepositoryDto.model_validate(entity, from_attributes=True) for entity in rs]
    


def parse_ssh_simple(ssh_url: str) -> tuple[str, str]:
    """
    Простой парсер SSH-ссылки.
    Возвращает (owner, repo).
    """
    url = ssh_url.replace('.git', '')
    
    # Формат git@host:owner/repo
    if ':' in url and not url.startswith('ssh://'):
        parts = url.split(':')[-1].split('/')
    # Формат ssh://git@host/owner/repo
    else:
        parts = url.split('/')[-2:]
    
    owner = parts[-2]
    repo = parts[-1]
    
    return owner, repo