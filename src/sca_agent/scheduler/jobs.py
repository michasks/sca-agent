import asyncio
import uuid

import structlog
from sqlalchemy import ScalarResult

from sca_agent.db.repositories.branches_dao import BranchDaoService
from sca_agent.db.repositories.branches_scan_dao import BranchScanDaoService
from sca_agent.db.repositories.repositories_dao import RepositoryDaoService
from ..db.models import BranchScanResultEntity
from ..db.session import obtain_db_session_context
from ..fetcher.repo_fetcher import fetch_branch, get_last_remote_commit


async def clone_git_branch():
    logger = structlog.get_logger("scheduler.jobs.clone_git_branch")

    with obtain_db_session_context() as session:
        session.expire_on_commit = False
        branch_dao_service = BranchDaoService(session)
        branch_entity = branch_dao_service.get_not_fetched()
        if branch_entity is None:
            logger.info("No unfetched branches found")
            return

        logger.info("Found not fetched branch", branch_name=branch_entity)
        repository_entity = branch_entity.repository

        job_details_dict = {
            "repo_name": repository_entity.name,
            "project_name": repository_entity.project,
            "url": repository_entity.url,
            "branch": branch_entity.name
        }

    await asyncio.to_thread(fetch_branch, **job_details_dict)

    with obtain_db_session_context() as session:
        branch_service = BranchDaoService(session)
        branch_service.mark_as_fetched(branch_entity.id)

    logger.info("Repository was cloned successfully", repository_name=repository_entity.name)

async def scan_branch():
    logger = structlog.get_logger("scheduler.jobs.scan_branch")

    with obtain_db_session_context() as session:
        session.expire_on_commit = False
        branch_dao_service = BranchDaoService(session)
        branch_entity = branch_dao_service.get_not_fetched()
        if branch_entity is None:
            logger.info("No unfetched branches found")
            return

        logger.info("Found not fetched branch", branch_name=branch_entity)
        repository_entity = branch_entity.repository

        job_details_dict = {
            "repo_name": repository_entity.name,
            "project_name": repository_entity.project,
            "url": repository_entity.url,
            "branch": branch_entity.name
        }

    await asyncio.to_thread(fetch_branch, **job_details_dict)

    with obtain_db_session_context() as session:
        branch_service = BranchDaoService(session)
        branch_service.mark_as_fetched(branch_entity.id)

    logger.info("Repository was cloned successfully", repository_name=repository_entity.name)



async def validate_branch_state(repository_id: uuid.UUID) -> None:
    with obtain_db_session_context() as session:
        repo_service = RepositoryDaoService(session)
        repository_entity = repo_service.get_by_id(repository_id)

        branch_scan_service = BranchScanDaoService(session)
        branch_uuids: list[uuid.UUID] = [branch.id for branch in repository_entity.branches]
        branch_scan_results: ScalarResult[BranchScanResultEntity] = branch_scan_service.get_last_scans(branch_uuids)

    for scan_result in branch_scan_results:
        repo_name = scan_result.branch.repository.name
        last_scan_hash_commit: str = scan_result.committed_hash
        last_remote_hash_commit: str = get_last_remote_commit(
            repository_entity.url,
            scan_result.branch.name
        )

