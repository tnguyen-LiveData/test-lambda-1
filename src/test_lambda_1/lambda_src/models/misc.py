from aws_utils.fastapi.models import SystemAccount, User
from pydantic import BaseModel


class VersionModel(BaseModel):
    entity: User | SystemAccount | None
    version: str
    deployment_timestamp: str
