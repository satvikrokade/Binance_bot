import requests
import logging

logger = logging.getLogger(__name__)

class FuturesRestClient:
    BASE_URL = "http://localhost:5001"  

    def __init__(self):
        self.session = requests.Session()

    def _request(self, method, path, params=None):
        url = self.BASE_URL + path
        params = params or {}

        logger.info("REQUEST %s %s %s", method, url, params)

        try:
            if method == "GET":
                resp = self.session.get(url, params=params)
            elif method == "POST":
                resp = self.session.post(url, params=params)
            elif method == "DELETE":
                resp = self.session.delete(url, params=params)
            else:
                raise ValueError("Unsupported HTTP method")

            logger.info("RESPONSE %s %s", resp.status_code, resp.text)
            resp.raise_for_status()
            return resp.json()

        except Exception as e:
            logger.exception("HTTP request failed")
            raise

    def post(self, path, params=None):
        return self._request("POST", path, params)

    def get(self, path, params=None):
        return self._request("GET", path, params)

    def delete(self, path, params=None):
        return self._request("DELETE", path, params)
