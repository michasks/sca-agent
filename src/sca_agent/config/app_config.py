# app/constants.py
"""Общие константы приложения."""

# Соглашение: константы пишутся ЗАГЛАВНЫМИ буквами
REPOSITORIES_LOCAL_PATH: str = '/tmp/sca_agent'


def get_repo_path(repository_name: str) -> str:
    return REPOSITORIES_LOCAL_PATH + '/' + repository_name