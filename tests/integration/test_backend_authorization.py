import argparse
import json
from urllib.parse import urlsplit

import boto3
import requests
from aws_utils.constants import cognito as CognitoConstants
from cdk_constants import alb as AlbConstants
from cdk_constants import exports as ExportConstants

# the following will have to be adjusted for your environment
API_VERSION = 'v1'

# region TODO: Test backend: remove the following line once the constant is properly set up in cdk-constants
AlbConstants.TEST_LAMBDA_1 = 'test-lambda'  # type:ignore
# endregion


def get_json_with_bearer_token(url: str, domain: str, access_token: str) -> dict:
    response = requests.get(
        url=url,
        headers=dict(
            Authorization=f'Bearer {access_token}',
            Host=domain
        )
    )
    return response.json()


def get_json_without_bearer_token(url: str, domain: str) -> dict:
    response = requests.get(
        url=url,
        headers=dict(
            Host=domain
        )
    )
    return response.json()


def backend_credentials_auth(user_pool_id: str, client_id: str, client_secret: str) -> str:
    try:
        print("Authenticating with Cognito.")
        region = user_pool_id.split("_")[0]
        openid_config_url = (
            f'https://cognito-idp.{region}.amazonaws.com/{user_pool_id}/.well-known/openid-configuration'
        )
        token_endpoint = requests.get(openid_config_url).json()['token_endpoint']

        response = requests.post(
            url=token_endpoint,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            auth=(client_id, client_secret),
            data={'grant_type': 'client_credentials'}
        )
        response.raise_for_status()
        token = response.json()['access_token']
        return token

    except Exception as e:
        print(f"Error authenticating with Cognito: {e}")
        raise


def parse_args() -> tuple[str, str | None]:
    parser = argparse.ArgumentParser(description="test backend authorization")
    parser.add_argument("--env", type=str, required=True, help="The environment of the Lambda")
    parser.add_argument("--shared-env", type=str, help="The environment of the Cognito user pool if different")
    args = parser.parse_args()

    print(f"{args.env=}; {args.shared_env=}")

    return (args.env, args.shared_env)


# you have to be logged into AWS CLI with correct permissions for this to work
def main():

    # Part 0: Parse the command line arguments

    # for example, python test_backend_authorization.py --env=test-ech --shared-env=test
    env, shared_env = parse_args()

    # Part 1: Get the domain and URLs for the API

    cloudformation_client = boto3.client('cloudformation')

    exports_response = cloudformation_client.list_exports()
    export_name = f'{ExportConstants.ALB_FRIENDLY_URLS}-{env}'
    exports = [
        export for export in exports_response['Exports']
        if export['Name'] == export_name
    ]
    domain = urlsplit(json.loads(exports[0]['Value'])[0]).netloc

    base_url = f'https://{domain}/' + AlbConstants.TEST_LAMBDA_1  # type: ignore
    version_url = f'{base_url}/api/{API_VERSION}/version'
    protected_sum_url = f'{base_url}/api/{API_VERSION}/protected/sum?x=2&y=3'

    # Part 2: Get the access token for the backend client

    user_pool_export_name = f'{CognitoConstants.USER_POOL_ID}-{shared_env or env}'
    exports_response = cloudformation_client.get_paginator('list_exports').paginate().build_full_result()
    export = next((export for export in exports_response['Exports'] if export['Name'] == user_pool_export_name))
    user_pool_id = export['Value']

    cognito_client = boto3.client('cognito-idp')

    upc_response = cognito_client.list_user_pool_clients(UserPoolId=user_pool_id)

    bc_name = 'TestLambda1BackEndUserPoolClient'  # see stack code
    backend_client_id = next((bc for bc in upc_response['UserPoolClients'] if bc['ClientName'] == bc_name))['ClientId']

    user_pool_client_desc = cognito_client.describe_user_pool_client(
        UserPoolId=user_pool_id,
        ClientId=backend_client_id
    )
    client_secret = user_pool_client_desc['UserPoolClient']['ClientSecret']

    access_token = backend_credentials_auth(user_pool_id, backend_client_id, client_secret)

    # Part 3: run the tests

    print('testing backend client authentication...')

    version_or_error = get_json_with_bearer_token(protected_sum_url, domain, access_token)
    print(f'Protected sum(2,3) (With Token): {version_or_error}')

    version_or_error = get_json_without_bearer_token(protected_sum_url, domain)
    print(f'Protected sum(2,3) (Without Token): {version_or_error}')

    version_or_error = get_json_without_bearer_token(version_url, domain)
    print(f'Unprotected Version (Without Token): {version_or_error}')


if __name__ == '__main__':
    main()
