from typing import Any

from flask_restful import Resource


class TestResource(Resource):
    """ Test resource returning a fixed JSON object """

    # Default response returned by the GET method
    DEFAULT_RESPONSE: dict[str, Any] = {
        "location_id": "test",
        "location_name": "test",
        "latitude": 0.0,
        "longitude": 0.0
    }

    def get(self) -> tuple[dict[str, Any], int]:
        """ Return the default response and the 200 OK status code """
        return self.DEFAULT_RESPONSE, 200
