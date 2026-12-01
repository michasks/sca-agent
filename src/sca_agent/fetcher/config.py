"""YAML configuration loader for repository fetch lists."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field


class RepositoryConfig(BaseModel):
    """Configuration for a single repository to fetch."""

    name: str = Field(description="Display name used in logs")
    url: str = Field(description="Git HTTPS or SSH URL")
    local_path: str = Field(description="Local working directory on the machine")
    branch: Optional[str] = Field(default=None, description="Branch or tag to use")


class FetcherConfig(BaseModel):
    """Top-level fetcher configuration."""

    repositories: list[RepositoryConfig]

    @classmethod
    def load(cls, path: str | Path) -> FetcherConfig:
        """Load and validate a fetcher_config.yaml file.

        Raises ``yaml.YAMLError`` if the file is malformed,
        and ``pydantic.ValidationError`` if required fields are missing.
        """
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "repositories" not in data:
            raise ValueError("fetcher_config.yaml must contain a 'repositories' list")
        repos = [RepositoryConfig(**r) for r in data["repositories"]]
        return cls(repositories=repos)
