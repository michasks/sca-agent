import uuid

from fastapi import APIRouter, Depends
import structlog
from sca_agent.db.repositories.branches_dao import BranchDaoService, createBranchService
from .schemas.dto import BranchCreateRq, BranchDto

router: APIRouter = APIRouter(prefix="/repositories", tags=["branch_controller"])


logger = structlog.get_logger(__name__)

@router.post("/{repository_id}/branches")
async def create(
        repository_id: uuid.UUID,
        branch_create_rq: BranchCreateRq,
        service: BranchDaoService = Depends(createBranchService),
) -> BranchDto:
    created_branch: BranchDto = service.add_branch(repository_id, branch_create_rq.name)
    logger.info(f"Created new branch {created_branch.name}")
    return created_branch


@router.get("/{repository_id}/branches")
async def get(
        repository_id: uuid.UUID,
        service: BranchDaoService = Depends(createBranchService),
):
    repos_list: list[BranchDto] = service.list_by_repository(repository_id)
    return repos_list
