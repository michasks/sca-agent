from fastapi import APIRouter, Depends

from .schemas.dto import RepositoryCreateRq, RepositoryCreateRs, RepositoryDto
from sca_agent.db.repositories.repositories_dao import RepositoryDaoService, createRepositoryService

router: APIRouter = APIRouter(prefix="/repositories", tags=["project_controller"])


@router.post("")
async def create(
        repository: RepositoryCreateRq,
        service: RepositoryDaoService = Depends(createRepositoryService),
):
    created_repo: RepositoryDto = service.create(repository.url)
    return RepositoryCreateRs(id=created_repo.id)


@router.get("")
async def get(
        service: RepositoryDaoService = Depends(createRepositoryService),
):
    repos_list: list[RepositoryDto] = service.list_all()
    return repos_list
