import logging
from http import HTTPStatus

from aws_utils.fastapi.routers import SlashRouter
from fastapi import Depends
from services.misc import sum

from ..authorizers import VersionAuthenticator
from . import API_VERSION
from .docs import MiscAPIDocs

logger = logging.getLogger(__name__)

router = SlashRouter(
    prefix=f'/api/{API_VERSION}/protected',
    tags=['Misc Items'],
    responses={HTTPStatus.NOT_FOUND.value: {'description': 'Not found'}},
)


@router.get('/sum', responses={
    HTTPStatus.OK.value: MiscAPIDocs.VersionDocs.URL_RESPONSE_SUCCESS,
    HTTPStatus.FORBIDDEN.value: {'description': 'Not authorized'},
}, dependencies=[Depends(VersionAuthenticator)])
async def _sum(x: int, y: int) -> int:
    logger.debug(f'GET /protected/sum. Params: {x=}, {y=}')
    return await sum(x, y)
