from dataclasses import dataclass
from typing import Any

CONTENT_TYPE_JSON = 'application/json'
HTTP_UNAUTHORIZED_DESP = 'Client provides no credentials or invalid credentials'
NOT_AUTHENTICATED = 'Not authenticated'
UNAUTHORIZED_SUMMARY = 'No token found or the token was expired or revoked.'
SUCCESS = 'Success'
GENERIC_EXAMPLE_SUMMARY = 'response components'
SUCCESS_EXAMPLE_SUMMARY = 'successful response'
SUCCESS_TEMPLATE_SUMMARY = 'successful response template'
ISO_TYPE_STRING = '<iso format datetime string>'
TOKEN_LOCATIONS = 'APIGateway|AuthHeader|BFFSession|Body|QueryParams'


@dataclass
class Example:
    name: str
    summary: str
    value: Any

    def to_dict(self):
        return {
            'summary': self.summary,
            'value': self.value
        }


def make_example_response(description: str, examples: list[Example], content_type: str = CONTENT_TYPE_JSON) -> dict:
    return {
        'description': description,
        'content': {
            content_type: {
                'examples': {example.name: example.to_dict() for example in examples}
            }
        }
    }


class MiscAPIDocs:
    class VersionDocs:
        '''documentation constants specifically for the `api/v1/version` route'''
        URL_RESPONSE_EXAMPLES = {
            'generic': {
                'summary': 'Show the components of the version',
                'value': {
                    'entity': {
                        'access_token': 'access token',
                        'client_id': 'app client id or cognito user client id',
                        'token_location': TOKEN_LOCATIONS
                    },
                    'version': 'major.minor.patch',
                    'deployment_timestamp': ISO_TYPE_STRING
                }
            },
            'success': {
                'summary': SUCCESS_EXAMPLE_SUMMARY,
                'value': {
                    'entity': {
                        'access_token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                        'client_id': 'xxxea90g10qhpr6katnfpglxxx',
                        'token_location': 'AuthHeader'
                    },
                    'version': '1.2.3',
                    'deployment_timestamp': '2024-09-26T14:35:20Z'
                }
            }
        }

        URL_RESPONSE_SUCCESS = {
            'description': 'Success',
            'content': {
                CONTENT_TYPE_JSON: {
                    'examples': URL_RESPONSE_EXAMPLES
                }
            }
        }
