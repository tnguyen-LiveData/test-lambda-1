if __name__ == '__main__':
    # local testing. load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()
import json
import logging
from importlib.resources import files

from app.config import LOCAL, LOG_CONFIG_URL, state
from app.main import initialize_app
from aws_utils import ExceptionHandlers, setup_root_logger, standard_lambda_handler

if LOCAL:
    log_config_data = json.loads(
        (files('test_lambda_1') / 'cdk' / 'config' / 'LoggingConfig.json').read_text()
    )
else:
    log_config_data = state.httpx_client.get(LOG_CONFIG_URL).json()

setup_root_logger(config_dict=log_config_data)
logger = logging.getLogger('test_lambda_1')

app, fastapi_handler, deferred_coldstart = initialize_app()


@standard_lambda_handler(
    logger=logger,
    logconfig_url=LOG_CONFIG_URL,
    exception_handler=ExceptionHandlers.SUCCESS,
    deferred_coldstart=deferred_coldstart,
)  # type: ignore
def handler(event, context):
    return fastapi_handler(event, context)


if __name__ == '__main__':
    import uvicorn  # uvicorn is only needed when testing locally

    uvicorn.run(app, host='127.0.0.1', port=8000)
