from providers import transitous
from tools.utils import handle_errors, tool_config

client = transitous.TransitousApiClient()


def register(mcp):

    @mcp.tool(
        **tool_config("Plan a journey", "Planning a journey", "Planned a journey")
    )
    @handle_errors
    def plan_journey(
        from_station_id: str,
        to_station_id: str,
        time: str | None = None,
        arrive_by: bool = False,
        max_transfers: int = 5,
        limit: int = 3,
        transport_modes: list[str] | None = None,
    ):
        """Plan a journey.

        Args:
            from_station_id: Departure station ID, as returned by the 'search_stations' tool.
            to_station_id: Destination station ID, as returned by the 'search_stations' tool.
            time: The timestamp for the journey start, in ISO 8601 format (e.g., '2026-12-29T14:00:57Z'). None defaults to current time.
            arrive_by: Whether the time is arrival time.
            max_transfers: The maximum number of transfers in the journey.
            limit: How many journeys can be returned.
            transport_modes: Optional list of allowed public transport modes.
                Supported values:
                - TRANSIT: All public transport modes
                - RAIL: All railway modes
                - HIGHSPEED_RAIL: High-speed trains
                - LONG_DISTANCE: Intercity trains
                - NIGHT_RAIL: Night trains
                - REGIONAL_RAIL: Regional trains
                - SUBURBAN: Suburban trains (e.g., S-Bahn)
                - SUBWAY: Metro and underground trains
                - TRAM: Trams
                - BUS: Local buses
                - COACH: Long-distance buses
                - FERRY: Ferries
                - AIRPLANE: Flights
                - FUNICULAR: Funicular railways
                - AERIAL_LIFT: Cable cars and gondolas
                - ODM: On-demand transport
                - RIDE_SHARING: Ride sharing
                - OTHER: Other public transport modes

                If None, all public transport modes are allowed.
                Example: ["REGIONAL_RAIL", "SUBURBAN", "BUS"].
                Note: Some transit lines may be incorrectly classified in the underlying transit data.
                As a result, filtering by transport mode may exclude relevant connections."""
        response = client.plan_journey(
            from_station_id,
            to_station_id,
            time,
            arrive_by,
            max_transfers,
            limit,
            transport_modes,
        )
        return response

    @mcp.tool(
        **tool_config("Get trip details", "Reading trip details", "Got trip details")
    )
    @handle_errors
    def get_trip_details(trip_id: str):
        """Get information about a trip.

        Args:
            trip_id: The trip ID, as returned by the 'plan_journey' tool.
        """

        response = client.get_trip_details(trip_id)
        return response

    @mcp.tool(
        **tool_config(
            "Refresh journey information",
            "Refreshing journey",
            "Refreshed journes",
        )
    )
    @handle_errors
    def refresh_journey(journey_id: str):
        """Refresh a previously planned journey with the latest available real-time information.

        Returns updated departure and arrival times, delays, platform changes,
        cancellations, and journey details without planning a new journey.

        Args:
            journey_id: The journey ID, as returned by the 'plan_journey' tool.
        """
        response = client.refresh_journey(journey_id)
        return response
