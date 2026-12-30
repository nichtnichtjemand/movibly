from collections import defaultdict
from datetime import UTC, datetime, timedelta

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
        response["level"] = data["place"].get("level")
        response["lat"] = round(data["place"]["lat"], 6)
        response["lon"] = round(data["place"]["lon"], 6)
        response["routes"] = {mode: sorted(names) for mode, names in grouped.items()}

        return response

    def get_departures(
        self, stop_id: str, time=None, mode: str = "REALTIME", window=3600
    ):
        if time is None:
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

    def plan_journey(
        self, from_station_id, to_station_id, time, arrive_by, max_transfers, limit
    ):
        api_response = requests.get(
            f"{BASE_URL}/v6/plan",
            params={
                "fromPlace": from_station_id,
                "toPlace": to_station_id,
                "numItineraries": limit,
                "maxItineraries": limit,
                "time": time,
                "arriveBy": str(arrive_by).lower(),
                "maxTransfers": max_transfers,
            },
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        api_response.raise_for_status()
        data = api_response.json()
        journeys = [
            {
                "id": j["id"],
                "departure": j["startTime"],
                "arrival": j["endTime"],
                "duration_minutes": j["duration"] / 60,
                "transfers": j["transfers"],
                "legs": [
                    {
                        "mode": leg["mode"],
                        "line": leg.get("displayName"),
                        "from": leg["from"]["name"],
                        "to": leg["to"]["name"],
                        "departure": leg["startTime"],
                        "arrival": leg["endTime"],
                        "scheduled_departure": leg["scheduledStartTime"],
                        "scheduled_arrival": leg["scheduledEndTime"],
                        "departure_platform": leg["from"].get("track"),
                        "arrival_platform": leg["to"].get("track"),
                        "realtime": leg["realTime"],
                        "trip_id": leg.get("tripId"),
                        "cancelled": leg.get("cancelled", False),
                        "scheduled_departure_platform": leg["from"].get(
                            "scheduledTrack"
                        ),
                        "scheduled_arrival_platform": leg["to"].get("scheduledTrack"),
                    }
                    for leg in j["legs"]
                ],
            }
            for j in data["itineraries"]
        ]
        return journeys

    def get_arrivals(
        self, stop_id: str, time=None, mode: str = "REALTIME", window=3600
    ):
        if time is None:
            time = datetime.now(UTC)
        else:
            time = datetime.fromisoformat(time).astimezone(UTC)
        time += timedelta(seconds=window)
        time = time.strftime("%Y-%m-%dT%H:%M:%SZ")

        api_response = requests.get(
            f"{BASE_URL}/v6/stoptimes",
            params={
                "stopId": stop_id,
                "realtimeMode": mode,
                "time": time,
                "window": window,
                "arriveBy": True,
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
                "origin": d.get("tripFrom", {}).get("name"),
                "origin_id": d.get("tripFrom", {}).get("stopId"),
                "arrival": d["place"].get("arrival"),
                "scheduled_arrival": d["place"].get("scheduledArrival"),
                "platform": d["place"].get("track"),
                "mode": d["mode"],
                "realtime": d["realTime"],
                "cancelled": d["cancelled"],
                "trip_id": d["tripId"],
            }
            for d in data["stopTimes"][:10]
        ]
        return departures

    def get_trip_details(self, trip_id: str):
        api_response = requests.get(
            f"{BASE_URL}/v6/trip",
            params={
                "tripId": trip_id,
                "detailedLegs": False,
            },
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        api_response.raise_for_status()

        data = api_response.json()

        stop_keys = {
            "name",
            "stopId",
            "arrival",
            "departure",
            "scheduledArrival",
            "scheduledDeparture",
            "track",
            "cancelled",
        }

        def filter_stop(stop):
            return {k: v for k, v in stop.items() if k in stop_keys}

        legs = [
            {
                "trip_id": leg["tripId"],
                "line": leg["displayName"],
                "mode": leg["mode"],
                "realtime": leg["realTime"],
                "cancelled": leg.get("cancelled", False),
                "stops": [
                    filter_stop(stop)
                    for stop in [
                        leg["from"],
                        *leg.get("intermediateStops", []),
                        leg["to"],
                    ]
                ],
            }
            for leg in data["legs"]
        ]

        return legs

    def get_nearby_stations(self, location: str, limit: int = 5):
        places = self.get_geocode(
            location,
            type="PLACE,ADDRESS",
            limit=1,
        )

        if not places:
            return []

        place = places[0]

        response = requests.get(
            f"{BASE_URL}/v1/reverse-geocode",
            params={
                "place": f"{place['lat']},{place['lon']}",
                "type": "STOP",
                "numResults": limit,
            },
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )

        response.raise_for_status()

        data = response.json()

        return [
            {
                "name": item["name"],
                "id": item["id"],
                "areas": [area["name"] for area in item.get("areas", [])],
            }
            for item in data
        ]

    def refresh_journey(self, journey_id):
        api_response = requests.get(
            f"{BASE_URL}/v6/refresh-itinerary",
            params={
                "itineraryId": journey_id,
                "detailedLegs": False,
            },
            timeout=3,
            headers={
                "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
            },
        )
        api_response.raise_for_status()
        data = api_response.json()
        journeys = [
            {
                "id": j["id"],
                "departure": j["startTime"],
                "arrival": j["endTime"],
                "duration_minutes": j["duration"] / 60,
                "transfers": j["transfers"],
                "legs": [
                    {
                        "mode": leg["mode"],
                        "line": leg.get("displayName"),
                        "from": leg["from"]["name"],
                        "to": leg["to"]["name"],
                        "departure": leg["startTime"],
                        "arrival": leg["endTime"],
                        "scheduled_departure": leg["scheduledStartTime"],
                        "scheduled_arrival": leg["scheduledEndTime"],
                        "departure_platform": leg["from"].get("track"),
                        "arrival_platform": leg["to"].get("track"),
                        "realtime": leg["realTime"],
                        "trip_id": leg.get("tripId"),
                        "cancelled": leg.get("cancelled", False),
                        "scheduled_departure_platform": leg["from"].get(
                            "scheduledTrack"
                        ),
                        "scheduled_arrival_platform": leg["to"].get("scheduledTrack"),
                    }
                    for leg in j["legs"]
                ],
            }
            for j in [data]
        ]
        return journeys


client = TransitousApiClient()
print(
    client.refresh_journey(
        "CqwBCgdJQ0UgNjI1EiIyMDI2MTIzMF8xMDo1MV9kZS1ERUxGSV8zNTMyOTYwMzQ3GhVkZS1ERUxGSV9kZTowOTU2NDo1MTAhJUG4Agq5SEApAtvBiH0qJkAyG2RlLURFTEZJX2RlOjA5MTYyOjEwMDoyMjoyMjkdsRafAhJIQEEkY7X5fx0nQEicndTZBlDYu9TZBloOSElHSFNQRUVEX1JBSUxgAWkAAAAAAADwPw=="
    )
)
