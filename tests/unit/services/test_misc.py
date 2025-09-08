import os

import pytest
from aws_utils.constants import env_vars as EnvVarConstants
from aws_utils.fastapi.models import SystemAccount, User
from models.misc import VersionModel


@pytest.fixture(scope='module', autouse=True)
def services_import():
    global MiscServices
    from services import misc
    MiscServices = misc


async def test_get_version_entity_none():
    return await helper_get_version(None)


async def test_get_version_entity_user(user_fixture):
    return await helper_get_version(user_fixture)


async def test_get_version_entity_system_account(system_account_fixture):
    return await helper_get_version(system_account_fixture)


async def test_get_sum():
    # Given
    x = 1
    y = 2

    # When
    result = await MiscServices.sum(x, y)

    # Then
    assert result == 3


async def helper_get_version(entity: User | SystemAccount | None):
    result = await MiscServices.get_version(entity)

    assert result == VersionModel(
        entity=entity,
        version=os.environ[EnvVarConstants.LAMBDA_VERSION],
        deployment_timestamp=os.environ[EnvVarConstants.LAMBDA_DEPLOYMENT_TIMESTAMP]
    )
