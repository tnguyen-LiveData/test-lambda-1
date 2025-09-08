import asyncio
import logging

from api.v1.misc import router as misc_router
from api.v1.protected import router as protected_router
from bff_auth import setup_bff_auth_lambda

from fastapi import FastAPI

from .config import ALB_APP_PATH, DEBUG, SWAGGER_ENABLED, VERSION

# TODO: Add database stuff in
# from .database import db_config

BROTLI_COMPRESSION = 'brotli'

# region logger
logger = logging.getLogger(__name__)
# endregion

# region asyncio loop
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
if DEBUG:
    loop.set_debug(enabled=True)
# endregion

# region FastAPI app
# TODO: This is a workaround for the issue with the OAuth2AuthorizationCodeBearer flow in Swagger UI
#       https://github.com/swagger-api/swagger-ui/pull/9996


def custom_openapi(original_openapi):
    schema = original_openapi().copy()
    if (
        'authorizationCode'
        in (
            schema['components']['securitySchemes']['OAuth2AuthorizationCodeBearer or Oauth2ClientCredentials']['flows']
        )
    ):
        del schema['components']['securitySchemes']['OAuth2AuthorizationCodeBearer or Oauth2ClientCredentials'][
            'flows'
        ]['authorizationCode']
    return schema


def initialize_app():
    app = FastAPI(
        title='Test Lambda 1 FastAPI',
        root_path=f'/{ALB_APP_PATH}',
        openapi_url='/openapi.json' if SWAGGER_ENABLED else None,
        version=VERSION,
        debug=DEBUG,
        swagger_ui_init_oauth=dict(
            appName='Test Lambda 1 API',
            usePkceWithAuthorizationCodeGrant=True,
        ),
    )

    mangum_handler, deferred_coldstart, _ = setup_bff_auth_lambda(app)

    app.include_router(misc_router)
    app.include_router(protected_router)

    return app, mangum_handler, deferred_coldstart


# endregion
