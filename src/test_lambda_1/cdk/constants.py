from pathlib import Path

PACKAGE_ROOT = Path(__file__).parent
CONFIG_ROOT = PACKAGE_ROOT / 'config'
AUTH_CONFIG_FILE = CONFIG_ROOT / 'AuthConfig.json'
LOG_CONFIG_FILE = CONFIG_ROOT / 'LoggingConfig.json'
