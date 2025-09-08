import json
from importlib.resources import files
from typing import cast
from urllib.parse import urlsplit

import aws_cdk as cdk
import aws_cdk.aws_elasticloadbalancingv2_targets as targets
from aws_cdk import aws_cognito as cognito
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_elasticloadbalancingv2 as elbv2
from aws_cdk import aws_lambda as lambda_
from aws_utils import AccessType, generate_scope
from aws_utils.constants import cognito as CognitoConstants
from aws_utils.constants import env_vars as EnvVarConstants
from cdk_constants import alb as AlbConstants
from cdk_constants import exports as ExportConstants
from cdk_utils import GatewayVpcEndpoint, InterfaceVpcEndpoint, LDApp, LDStack, classproperty
from ld_constructs.lambda_extensions import ConfigData, ConfigExtension
from ld_constructs.lambdas import LambdaWithExtensions

from .. import __version__
from .constants import AUTH_CONFIG_FILE, LOG_CONFIG_FILE

print(f'{__package__} {__version__=}')

# export constants
FRIENDLY_PUBLIC_URL = 'FriendlyPublicUrl'
FRIENDLY_PRIVATE_URL = 'FriendlyPrivateUrl'


class TestLambda1Stack(LDStack):
    @classproperty
    def aws_subnet_interfaces(self) -> dict[ec2.SubnetType, set[InterfaceVpcEndpoint]]:

        return {
            # region TODO: VPCE: Add additional VPC interface endpoints as needed for access to other AWS services
            ec2.SubnetType.PRIVATE_WITH_EGRESS: {
                InterfaceVpcEndpoint.SNS,
            }
            # endregion
        }

    @classproperty
    def aws_subnet_gateways(self) -> dict[ec2.SubnetType, set[GatewayVpcEndpoint]]:
        return {
            ec2.SubnetType.PRIVATE_WITH_EGRESS: {
                GatewayVpcEndpoint.S3,
                GatewayVpcEndpoint.DYNAMODB,
            }
        }

    def get_private_subnets(self) -> ec2.SubnetSelection:
        return ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS)

    def __init__(
        self, scope: LDApp, construct_id: str, *,
        vpc: ec2.IVpc | None = None,
        frontend_client: cognito.IUserPoolClient | None = None,
        alb_priority_offset: int | None = None,
        alb_friendly_urls: list[str] | None = None,
        **kwargs
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.env = self.ensure_context('env')
        # get the offset info
        if alb_priority_offset is not None:
            self.alb_priority_offset = alb_priority_offset
        else:
            self.alb_priority_offset = int(self.get_exported_value_via_boto3(ExportConstants.ALB_OFFSET_FOR_ENV))

        self.vpc = self.get_vpc(vpc)
        self.private_subnets = self.get_private_subnets()

        user_pool, user_pool_id = self.get_user_pool()

        if frontend_client:
            frontend_client_id = frontend_client.user_pool_client_id
        else:
            frontend_client_id = self.get_exported_value(ExportConstants.ALB_FRONTEND_USER_POOL_CLIENT_ID)

        if alb_friendly_urls:
            alb_urls = alb_friendly_urls
        else:
            alb_urls = json.loads(self.get_exported_value_via_boto3(ExportConstants.ALB_FRIENDLY_URLS))
        alb_urls = [url.removesuffix('/') for url in alb_urls]
        domain_names: list[str] = [urlsplit(alb_url).netloc for alb_url in alb_urls]

        # create the user pool clients
        resource_server_config = self.get_context('resource_server', {})
        resource_server_id, all_oath_scopes = self.create_cognito_resource_server(
            user_pool,
            resource_server_config
        )
        backend_user_pool_client_id = self.create_backend_user_pool_client(
            user_pool=user_pool,
            oauth_scopes=all_oath_scopes
        )

        self.ld_lambda = self.create_lambda(
            user_pool_id=user_pool_id,
            frontend_client_id=frontend_client_id,
            backend_user_pool_client_id=backend_user_pool_client_id,
            resource_server_id=resource_server_id)
        self.setup_bff_auth_permissions(self.ld_lambda.function)

        self.create_alb_listener_rules(
            domain_names,
            self.ld_lambda,
            self.alb_priority_offset
        )

        # region outputs
        # store the outputs in a dictionary for easy access in a composite app
        self.outputs = {
            FRIENDLY_PUBLIC_URL: f'{alb_urls[0]}/test-lambda',
            CognitoConstants.USER_POOL_ID: user_pool_id,
            CognitoConstants.BACKEND_CLIENT_ID: backend_user_pool_client_id,
        }
        if len(alb_urls) > 1:
            self.outputs[FRIENDLY_PRIVATE_URL] = f'{alb_urls[1]}/test-lambda'
        # output the values - nothing is "exported" though
        cdk.CfnOutput(self, FRIENDLY_PUBLIC_URL, value=self.outputs[FRIENDLY_PUBLIC_URL])
        if FRIENDLY_PRIVATE_URL in self.outputs:
            cdk.CfnOutput(self, FRIENDLY_PRIVATE_URL, value=self.outputs[FRIENDLY_PRIVATE_URL])
        cdk.CfnOutput(self, CognitoConstants.USER_POOL_ID, value=self.outputs[CognitoConstants.USER_POOL_ID])
        cdk.CfnOutput(self, CognitoConstants.BACKEND_CLIENT_ID, value=self.outputs[CognitoConstants.BACKEND_CLIENT_ID])
        # endregion outputs

    def create_lambda(
        self, *,
        user_pool_id: str,
        frontend_client_id: str,
        backend_user_pool_client_id: str,
        resource_server_id: str
    ) -> LambdaWithExtensions:
        overwrite_config: bool = self.ensure_context('overwrite_config')
        ld_lambda = LambdaWithExtensions(
            self, f'{self.name}Lambda', __version__,
            description='test lambda generate',
            lambda_code_folder=str(files('test_lambda_1') / 'lambda_src'),
            exclude=[".env"],
            memory_size=self.ensure_context('lambda_memory_size'),
            snap_start=(
                lambda_.SnapStartConf.ON_PUBLISHED_VERSIONS if self.ensure_context('lambda_snap_start') else None
            ),
            timeout=cdk.Duration.seconds(self.ensure_context('lambda_timeout')),
            # TODO: PERMISSIONS: Add additional permissions as needed to access services
            # initial_policy=[iam.PolicyStatement(
            #     effect=iam.Effect.ALLOW,  # needed by aws_utils.authorizer
            #     actions=['cognito-idp:AddCustomAttributes'],
            #     resources=[
            #         self.format_arn(service='cognito-idp', resource='userpool', resource_name=self.user_pool_id)
            #     ],
            # )],
            extra_env_vars={
                EnvVarConstants.ALB_APP_PATH: "test-lambda",
                EnvVarConstants.USER_POOL_ID: user_pool_id,
                EnvVarConstants.FRONTEND_CLIENT_ID: frontend_client_id,
                'RESOURCE_SERVER_ID': resource_server_id,
                EnvVarConstants.BACKEND_CLIENT_ID: backend_user_pool_client_id
            },
            extensions=[
                ConfigExtension(
                    self,
                    config_data=[
                        ConfigData(LOG_CONFIG_FILE, EnvVarConstants.LOG_CONFIG_URL, overwrite=overwrite_config),
                        ConfigData(AUTH_CONFIG_FILE, EnvVarConstants.AUTH_CONFIG_URL, overwrite=overwrite_config),
                    ]
                ),
            ],
            vpc=self.vpc,
            vpc_subnets=self.private_subnets,
        )
        return ld_lambda

    def create_cognito_resource_server(
        self,
        user_pool: cognito.IUserPool,
        resource_server_config: dict[str, str | list[dict[str, str]]]
    ) -> tuple[str, list[cognito.OAuthScope]]:
        all_oath_scopes = []

        resource_server_id = f"{resource_server_config['id']}-{self.env}"
        scopes = [
            dict(
                name=generate_scope(scope['entity'], AccessType(scope['action'])),
                description=scope['desc']
            ) for scope in cast(list[dict[str, str]], resource_server_config['scopes'])
        ]

        resource_server = user_pool.add_resource_server(
            f"ResourceServer{resource_server_config['id']}",
            identifier=resource_server_id,
            scopes=[
                cognito.ResourceServerScope(scope_name=scope['name'], scope_description=scope['description'])
                for scope in scopes
            ]
        )

        all_oath_scopes.extend([
            cognito.OAuthScope.resource_server(
                resource_server,
                cognito.ResourceServerScope(scope_name=scope['name'], scope_description=scope['description'])
            ) for scope in scopes
        ])
        if not all_oath_scopes:
            # since we use OAuth flows, at least one OAuth scope is required
            all_oath_scopes = [cognito.OAuthScope.OPENID]

        return resource_server_id, all_oath_scopes

    def create_backend_user_pool_client(
        self, *,
        user_pool: cognito.IUserPool,
        oauth_scopes: list[cognito.OAuthScope]
    ) -> str:
        return cognito.UserPoolClient(
            self, 'BackEndUserPoolClient',
            user_pool_client_name='TestLambda1BackEndUserPoolClient',
            user_pool=user_pool,
            generate_secret=True,
            prevent_user_existence_errors=True,
            enable_token_revocation=True,
            o_auth=cognito.OAuthSettings(
                flows=cognito.OAuthFlows(
                    client_credentials=True
                ),
                scopes=oauth_scopes
            ),
            refresh_token_validity=cdk.Duration.days(30),
            access_token_validity=cdk.Duration.hours(1),
            id_token_validity=cdk.Duration.hours(1)).user_pool_client_id

    def create_alb_listener_rules(
        self,
        domain_names: list[str],
        ld_lambda: LambdaWithExtensions,
        alb_priority_offset: int
    ) -> None:
        for n, listener in enumerate(self.get_alb_listeners()):
            lambda_tg = elbv2.ApplicationTargetGroup(
                self, f'ImportedAlbListenerTestLambda1Tg{n}',
                targets=[targets.LambdaTarget(ld_lambda.alias)]  # type: ignore
            )

            # region TODO: ALB constants
            # move the following variable assignments to the cdk-constants libary (file alb.py)
            AlbConstants.TEST_LAMBDA_1 = 'test-lambda'  # type: ignore
            AlbConstants.APP_PRIORITY_REGISTRY[AlbConstants.TEST_LAMBDA_1] = 30_000  # type: ignore
            # endregion

            listener.add_action(
                f'ImportedAlbListenerAdminAction{n}',
                priority=(
                    AlbConstants.APP_PRIORITY_REGISTRY[AlbConstants.TEST_LAMBDA_1]  # type: ignore
                    + alb_priority_offset
                ),
                conditions=[
                    # the nth listener needs to be associated with the nth domain name
                    elbv2.ListenerCondition.host_headers([domain_names[n]]),
                    elbv2.ListenerCondition.path_patterns([
                        '/' + AlbConstants.TEST_LAMBDA_1,  # type: ignore
                        '/' + AlbConstants.TEST_LAMBDA_1 + '/*',  # type: ignore
                    ])
                ],
                action=elbv2.ListenerAction.forward([lambda_tg])
            )
