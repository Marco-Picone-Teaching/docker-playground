# Simple HTTP RESTful API Server. From the app folder run: python3 api_server.py
# In the container the same command is the CMD of the Docker image (PYTHONPATH=/app).

import signal
import sys
from types import FrameType
from typing import Any

from flask import Flask
from flask_restful import Api
from werkzeug.serving import make_server

from config.config_loader import ConfigLoader
from resources.test_resource import TestResource

# Configuration file (searched in the working directory and in the app folder)
CONF_FILE_PATH = "conf.yaml"

# Default configuration, used for the parameters not defined in the configuration file
DEFAULT_CONFIGURATION: dict[str, Any] = {
    "rest": {
        "api_prefix": "/api/iot",
        "host": "0.0.0.0",
        "port": 7070
    }
}


def handle_sigterm(signum: int, frame: FrameType | None) -> None:
    """ Stop the server when the container is stopped (docker stop sends SIGTERM to the main process) """
    sys.exit(0)


def create_app(api_prefix: str) -> Flask:
    """
    Create the Flask application and the RESTful API with the test resource
    :param api_prefix: Base path of the API endpoints (e.g., /api/iot)
    :return: The Flask application
    """
    app = Flask(__name__)
    api = Api(app)
    api.add_resource(TestResource, api_prefix + '/test',
                     endpoint="TestEndPoint",
                     methods=['GET'])
    return app


def main() -> None:
    """ Read the configuration, create the application and run the HTTP server until it is stopped """

    # Read the configuration file
    configuration = ConfigLoader.load(CONF_FILE_PATH, DEFAULT_CONFIGURATION)
    rest_configuration: dict[str, Any] = configuration["rest"]
    host: str = rest_configuration["host"]
    port: int = rest_configuration["port"]
    api_prefix: str = rest_configuration["api_prefix"]

    app = create_app(api_prefix)

    # In a container the process has PID 1 and ignores SIGTERM unless a handler is installed
    signal.signal(signal.SIGTERM, handle_sigterm)

    print("Starting HTTP RESTful API Server ...")
    http_server = make_server(host, port, app, threaded=True)
    print(f"HTTP RESTful API Server running on http://{host}:{port}{api_prefix}/test")

    try:
        http_server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        print("HTTP RESTful API Server stopped")
    finally:
        http_server.server_close()


if __name__ == "__main__":
    main()
