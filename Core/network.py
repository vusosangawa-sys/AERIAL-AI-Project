
import requests


class AerialNetwork:

    def __init__(self, timeout=10):
        self.timeout = timeout
        self.session = requests.Session()

    def is_connected(self):
        try:
            response = self.session.get(
                "https://www.google.com",
                timeout=self.timeout
            )
            return response.status_code == 200

        except requests.RequestException:
            return False

    def get(self, url, params=None):
        try:
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response

        except requests.RequestException as error:
            return {
                "error": str(error)
            }

    def close(self):
        self.session.close()
