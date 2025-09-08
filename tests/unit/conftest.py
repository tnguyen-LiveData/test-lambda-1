import json
import os
from unittest.mock import patch

import pytest
from aws_utils.constants import env_vars as EnvVarConstants
from aws_utils.fastapi.models import SystemAccount, TokenLocation, User


@pytest.fixture(scope='session', autouse=True)
def lambda_env_vars():
    '''Mocked environment variables.'''
    print('begin mocking env vars in conftest.py')
    with patch.dict(os.environ, {
        EnvVarConstants.ALB_APP_PATH: 'testing',
        EnvVarConstants.BACKEND_CLIENT_ID: 'testing',
        'COMPRESSION': 'testing',
        'DEBUG': json.dumps({"testing": True}),
        EnvVarConstants.LAMBDA_DEPLOYMENT_TIMESTAMP: 'testing',
        'DEV_ENV': json.dumps({"testing": True}),
        'ENV': 'testing',
        'LAMBDA_TIMEOUT': json.dumps({"testing": True}),
        'LOCAL': json.dumps({"testing": True}),
        EnvVarConstants.LOG_CONFIG_URL: 'testing',
        'RESOURCE_SERVER_ID': 'testing',
        'SWAGGER_ENABLED': json.dumps({"testing": True}),
        'TEST_HIS_DATA_ENV': json.dumps({"testing": True}),
        'TZ': 'testing',
        EnvVarConstants.LAMBDA_VERSION: 'testing',
    }):
        yield


@pytest.fixture
def user_fixture():
    preferred_username = 'john'
    given_name = 'John'
    family_name = 'Doe'
    name = 'John Doe'
    return User(
        access_token="mock_access_token",
        client_id="mock_client_id",
        token_location=TokenLocation.BFF_SESSION,
        username="johndoe",
        first_name=given_name,
        last_name=family_name,
        preferred_username=preferred_username,
        display_name=name,
        groups={"admin", "user"},
        roles=["admin", "editor"],
        access_allowed=[("resource1", "read"), ("resource2", "write")],
        access_denied=[("resource3", "read")],
        claims={
            "preferred_username": preferred_username,
            "given_name": given_name,
            "family_name": family_name,
            "name": name},
    )


@pytest.fixture
def system_account_fixture():
    return SystemAccount(
        access_token="mock_access_token",
        client_id="mock_client_id",
        token_location=TokenLocation.AUTHORIZATION_HEADER,
        scopes={"admin", "user"}
    )
