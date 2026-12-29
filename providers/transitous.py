import requests

BASE_URL = "https://api.transitous.org/api"


class TransitousApiClient:
    def __init__(self):
        pass

    def get_geocode(self, location: str, type: str = "STOP", limit: int = 5):
        response = requests.get(
            f"{BASE_URL}/v1/geocode",
            params={"text": location, "type": type, "numResults": limit},
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        response.raise_for_status()
        return response.json()
