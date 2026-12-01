"""Git repository cloning and updating for scanned projects (via Dulwich)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import structlog
from dulwich import porcelain
from dulwich.repo import Repo
from ..config.app_config import REPOSITORIES_LOCAL_PATH

logger = structlog.getLogger(__name__)


@dataclass(frozen=True)
class FetchedRepo:
    """Result of a fetch operation on a single repository."""

    name: str
    url: str
    branch: str
    local_path: str
    commit_hash: str


class GitFetchError(Exception):
    """Raised when a git clone or fetch fails."""

    def __init__(self, message: str, details: str = "") -> None:
        self.details = details
        super().__init__(message)


def fetch_branch(
        repo_name: str,
        project_name: str,
        url: str,
        branch: str,
) -> FetchedRepo:
    """Clone or update a repository and return metadata about it.

    * If ``local_path`` does **not** contain a ``.git`` → fresh clone via Dulwich.
    * Otherwise → fast update via ``git fetch`` + ``checkout`` (Dulwich porcelain).

    Raises
    ------
    GitFetchError
        When the clone or update fails.
    """

    path = Path(REPOSITORIES_LOCAL_PATH + '/' + project_name + '/' + repo_name).resolve()

    if not _is_git_repo(path):
        logger.info("[%-20s] Cloning %s (branch %s)", repo_name, url, branch)
        _clone(repo_name, url, path, branch)
    else:
        logger.info("[%-20s] Updating existing clone (branch %s)", repo_name, branch)
        _update(path, branch)

    has_build = any((path / f).exists() for f in ("pom.xml", "build.gradle"))
    if not has_build:
        logger.warning("[%-20s] No pom.xml or build.gradle found — is this a Java project?", repo_name)

    commit_hash = _get_commit_hash(path)
    return FetchedRepo(
        name=repo_name,
        url=url,
        branch=branch,
        local_path=str(path),
        commit_hash=commit_hash,
    )

def get_last_remote_commit(url: str, branch_name: str) -> str:
    remote_refs = porcelain.ls_remote(url)
    return remote_refs.get(b'refs/heads/' + branch_name.encode('utf-8'))

# ---- internal helpers ---------------------------------------------------------


def _is_git_repo(path: Path) -> bool:
    """Return True if *path* looks like a cloned Git repository."""
    return (path / ".git").exists()


def _clone(name: str, url: str, path: Path, branch: str) -> None:
    """Perform a fresh git clone with depth-1."""

    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)

    try:
        porcelain.clone(url, str(path), checkout=True, depth=1, ref=branch)
    except Exception as exc:
        raise GitFetchError(f"Failed to clone {url} into {path}", details=str(exc)) from exc

    current_commit = _get_commit_hash(path)

    logger.info("[%-20s] Clone complete. Current HEAD - [%s]", name, current_commit)


def _update(path: Path, branch: str) -> None:
    """
    1. Переключиться на указанную ветку
    2. Получить последние изменения из удалённого репозитория
    3. Принудительно синхронизировать локальную ветку с удалённой (аналог reset --hard)
    """
    repo = Repo(path)

    # 1. Переключиться на указанную ветку (обновить рабочую директорию)
    # Обратите внимание: если есть незакоммиченные изменения, checkout может завершиться неудачей; при необходимости можно использовать force=True
    porcelain.checkout(repo, target=branch, force=True)
    print(f"Checkout to branch: {branch}")

    # 2. Получить последние изменения из удалённого репозитория
    porcelain.fetch(repo, "origin")

    # 3. Получить SHA удалённой ветки и принудительно сбросить локальную ветку
    remote_ref: bytes = f"refs/remotes/origin/{branch}".encode()
    target_sha = repo.refs[remote_ref]

    porcelain.reset(repo, "hard", target_sha)
    print(f"Local branch {branch} synced with origin/{branch}")
    repo.close()


def _get_commit_hash(path: Path) -> str:
    """Return the current 40-char SHA-1 of HEAD."""
    repo: Repo = Repo(path)
    return str(repo.head())
