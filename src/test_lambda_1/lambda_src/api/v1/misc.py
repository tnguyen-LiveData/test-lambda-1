import logging
from http import HTTPStatus

from aws_utils.fastapi.routers import SlashRouter
from models.misc import VersionModel
from services.misc import get_version

from . import API_VERSION
from .docs import MiscAPIDocs

logger = logging.getLogger(__name__)

router = SlashRouter(
    prefix=f'/api/{API_VERSION}',
    tags=['Misc Items'],
    responses={HTTPStatus.NOT_FOUND.value: {'description': 'Not found'}},
)


@router.get('/version', responses={HTTPStatus.OK.value: MiscAPIDocs.VersionDocs.URL_RESPONSE_SUCCESS})
async def _get_version() -> VersionModel:
    logger.debug('GET /version')
    return await get_version(None)  # authenticated entity not required for this endpoint
