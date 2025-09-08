
from app.config import DEPLOYMENT_TIMESTAMP, VERSION
from aws_utils.fastapi.models import SystemAccount, User
from models.misc import VersionModel


async def get_version(entity: User | SystemAccount | None) -> VersionModel:
    return VersionModel(
        entity=entity,
        version=VERSION,
        deployment_timestamp=DEPLOYMENT_TIMESTAMP,
    )


async def sum(x: int, y: int) -> int:
    return x + y
