from app.config import RESOURCE_SERVER_ID
from aws_utils.fastapi.authorizers import (AnyAuthorizer, AuthenticatedAny, RequirePermission, RequireScope,
                                           TokenLocation)

TOKEN_LOCATIONS = [TokenLocation.AUTHORIZATION_HEADER, TokenLocation.BFF_SESSION]
VERSION_READ_PERMISSION = 'version#read'
VERSION_READ_SCOPE = f'{RESOURCE_SERVER_ID}/{VERSION_READ_PERMISSION}'

AuthenticatedAuthorizer = AuthenticatedAny(token_locator=TOKEN_LOCATIONS)

VersionAuthenticator = AnyAuthorizer(
    RequireScope(
        VERSION_READ_SCOPE,
        token_locator=TOKEN_LOCATIONS
    ),
    RequirePermission(
        VERSION_READ_PERMISSION,
        token_locator=TOKEN_LOCATIONS
    )
)
