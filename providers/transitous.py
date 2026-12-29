from collections import defaultdict
from datetime import UTC, datetime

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

    def get_station(self, stop_id: str):
        api_response = requests.get(
            f"{BASE_URL}/v6/stop",
            params={"stopId": stop_id},
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        api_response.raise_for_status()
        data = api_response.json()
        response = {}
        routes = data["routes"]

        grouped = defaultdict(set)

        for route in routes:
            name = route.get("routeShortName")
            mode = route.get("mode")

            if name and mode:
                grouped[mode].add(name)

        response["name"] = data["place"]["name"]
        response["stopId"] = data["place"]["stopId"]
        response["importance"] = round(data["place"]["importance"], 3)
        response["level"] = data["place"]["level"]
        response["lat"] = round(data["place"]["lat"], 6)
        response["lon"] = round(data["place"]["lon"], 6)
        response["routes"] = {mode: sorted(names) for mode, names in grouped.items()}

        return response

    def get_departures(
        self, stop_id: str, time=None, mode: str = "REALTIME", window="3600"
    ):
        time = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        api_response = requests.get(
            f"{BASE_URL}/v6/stoptimes",
            params={
                "stopId": stop_id,
                "realtimeMode": mode,
                "time": time,
                "window": window,
            },
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        api_response.raise_for_status()
        data = api_response.json()
        departures = [
            {
                "line": d["routeShortName"],
                "destination": d["headsign"],
                "departure": d["place"].get("departure"),
                "scheduled_departure": d["place"].get("scheduledDeparture"),
                "platform": d["place"].get("track"),
                "mode": d["mode"],
                "realtime": d["realTime"],
                "cancelled": d["cancelled"],
                "trip_id": d["tripId"],
            }
            for d in data["stopTimes"][:10]
        ]
        return departures
