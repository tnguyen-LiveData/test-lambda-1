import json
import logging
import os
from types import SimpleNamespace

from aws_utils import send_no_cookie_client
from aws_utils.constants import env_vars as EnvVarConstants

state = SimpleNamespace(httpx_client=send_no_cookie_client)
logger = logging.getLogger(__name__)

JSON_FALSE = json.dumps(False)

ALB_APP_PATH = os.environ[EnvVarConstants.ALB_APP_PATH]
BACKEND_CLIENT_ID = os.environ[EnvVarConstants.BACKEND_CLIENT_ID]
COMPRESSION = os.getenv('COMPRESSION', '').lower()
DEBUG = json.loads(os.getenv('DEBUG', JSON_FALSE))
DEPLOYMENT_TIMESTAMP = os.environ[EnvVarConstants.LAMBDA_DEPLOYMENT_TIMESTAMP]
DEV_ENV = json.loads(os.getenv('DEV_ENV', JSON_FALSE))
ENV = os.environ['ENV']
LAMBDA_TIMEOUT = json.loads(os.environ['LAMBDA_TIMEOUT'])
LOCAL = json.loads(os.getenv('LOCAL', JSON_FALSE))
LOG_CONFIG_URL = os.environ[EnvVarConstants.LOG_CONFIG_URL]
RESOURCE_SERVER_ID = os.environ['RESOURCE_SERVER_ID']
SWAGGER_ENABLED = json.loads(os.getenv('SWAGGER_ENABLED', JSON_FALSE))
TEST_HIS_DATA_ENV = json.loads(os.getenv('TEST_HIS_DATA_ENV', JSON_FALSE))
TZ = os.environ['TZ']
VERSION = os.environ[EnvVarConstants.LAMBDA_VERSION]


LD_ADMIN_GROUP = 'LD-ADMIN'
ADMIN_GROUP = 'ADMIN'
