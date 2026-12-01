"""Application-specific exceptions for repository service layer."""


class EntityNotFoundError(Exception):
    """Запись не найдена в БД."""
    def __init__(self, entity_name: str, entity_id: str):
        self.entity_name = entity_name
        self.entity_id = entity_id
        super().__init__(f"{entity_name} with id={entity_id!r} not found")


class RepositoryError(Exception):
    """Base exception for repository-related errors."""


class RepositoryNotFoundError(RepositoryError):
    """A repository with the given ID or name was not found."""


class RepositoryNameConflictError(RepositoryError):
    """A repository with this unique name already exists."""


class BranchError(Exception):
    """Base exception for branch-related errors."""


class BranchNotFoundError(BranchError):
    """A branch with the given ID was not found."""


class BranchAlreadyExistsError(BranchError):
    """A branch with this name already exists for the given repository."""
