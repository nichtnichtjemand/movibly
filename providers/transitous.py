from collections import defaultdict
from datetime import UTC, datetime, timedelta

import requests

BASE_URL = "https://api.transitous.org/api"


class TransitousApiClient:
    def __init__(self):
        pass

    def get_geocode(self, location: str, type: str = "STOP", limit: int = 5):
        data = self._request(
            "/v1/geocode",
            params={"text": location, "type": type, "numResults": limit},
        )
        return data

    def get_station(self, stop_id: str) -> dict:
        data = self._request(
            "/v6/stop",
            params={"stopId": stop_id},
        )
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
        self,
        stop_id: str,
        time=None,
        mode: str = "REALTIME",
        window=3600,
        limit: int = 10,
        line: str | None = None,
    ) -> list[dict]:
        return self._get_stop_events(
            stop_id, time, mode, window, limit, line, arrivals=False
        )

    def plan_journey(
        self,
        from_station_id,
        to_station_id,
        time,
        arrive_by,
        max_transfers,
        limit,
        transport_modes: list[str] | None = None,
    ) -> list[dict]:
        data = self._request(
            "/v6/plan",
            params={
                "fromPlace": from_station_id,
                "toPlace": to_station_id,
                "numItineraries": limit,
                "maxItineraries": limit,
                "time": time,
                "arriveBy": str(arrive_by).lower(),
                "maxTransfers": max_transfers,
                "transitModes": ",".join(transport_modes)
                if transport_modes is not None
                else "TRANSIT",
            },
        )
        journeys = self._format_journey(data)
        return journeys

    def get_arrivals(
        self,
        stop_id: str,
        time=None,
        mode: str = "REALTIME",
        window=3600,
        limit: int = 10,
        line=None,
    ) -> list[dict]:

        return self._get_stop_events(
            stop_id, time, mode, window, limit, line, arrivals=True
        )

    def _get_stop_events(
        self,
        stop_id: str,
        time=None,
        mode: str = "REALTIME",
        window=3600,
        limit=10,
        line=None,
        arrivals: bool = False,
    ):
        try:
            dt = (
                datetime.now(UTC)
                if time is None
                else datetime.fromisoformat(time).astimezone(UTC)
            )

            if arrivals:
                dt += timedelta(seconds=window)

            time = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            raise TransitousError("Invalid ISO 8601 Timestamp")

        data = self._request(
            "/v6/stoptimes",
            params={
                "stopId": stop_id,
                "realtimeMode": mode,
                "time": time,
                "window": window,
                "arriveBy": str(arrivals).lower(),
            },
        )
        events = data["stopTimes"]

        if line is not None:
            events = [
                d for d in events if d["routeShortName"].casefold() == line.casefold()
            ]
        formatted_data = [
            {
                "line": d["routeShortName"],
                **(
                    {
                        "origin": d.get("tripFrom", {}).get("name"),
                        "origin_id": d.get("tripFrom", {}).get("stopId"),
                    }
                    if arrivals
                    else {"destination": d["headsign"]}
                ),
                "arrival" if arrivals else "departure": d["place"].get(
                    "arrival" if arrivals else "departure"
                ),
                "scheduled_arrival" if arrivals else "scheduled_departure": d[
                    "place"
                ].get("scheduledArrival" if arrivals else "scheduledDeparture"),
                "platform": d["place"].get("track"),
                "mode": d["mode"],
                "realtime": d["realTime"],
                "cancelled": d["cancelled"],
                "trip_id": d["tripId"],
            }
            for d in events[:limit]
        ]
        return formatted_data

    def get_trip_details(self, trip_id: str) -> list[dict]:
        data = self._request(
            "/v6/trip",
            params={
                "tripId": trip_id,
                "detailedLegs": False,
            },
        )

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

        def filter_stop(stop) -> dict:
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

    def get_nearby_stations(self, location: str, limit: int = 5) -> list[dict]:
        places = self.get_geocode(
            location,
            type="PLACE,ADDRESS",
            limit=1,
        )

        if not places:
            return []

        place = places[0]

        data = self._request(
            "/v1/reverse-geocode",
            params={
                "place": f"{place['lat']},{place['lon']}",
                "type": "STOP",
                "numResults": limit,
            },
        )

        return [
            {
                "name": item["name"],
                "id": item["id"],
                "areas": [area["name"] for area in item.get("areas", [])],
            }
            for item in data
        ]

    def refresh_journey(self, journey_id: str) -> list[dict]:
        data = self._request(
            "/v6/refresh-itinerary",
            params={
                "itineraryId": journey_id,
                "detailedLegs": False,
            },
        )
        journeys = self._format_journey(data)
        return journeys

    def _request(self, endpoint: str, params):
        try:
            response = requests.get(
                f"{BASE_URL}{endpoint}",
                params=params,
                timeout=3,
                headers={
                    "User-Agent": "Movibly/0.1.0 (nichtnichtjemand@user.hackclub.app)"
                },
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise TransitousError("Transitous API timed out.")
        except requests.exceptions.HTTPError as e:
            response = e.response
            if response is None:
                raise TransitousError("No HTTP response received.") from e

            try:
                error_message = response.json().get("error") or response.reason
            except ValueError, AttributeError:
                error_message = response.reason

            raise TransitousError(
                f"HTTP {response.status_code}: {error_message}"
            ) from e

        except requests.exceptions.RequestException:
            raise TransitousError("Failed to communicate with Transitous.")

    def _format_journey(self, data):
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
            for j in data.get("itineraries", [data])
        ]
        return journeys


class TransitousError(Exception):
    pass
