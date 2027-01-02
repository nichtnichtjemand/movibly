from providers import transitous
from tools.utils import handle_errors, tool_config

client = transitous.TransitousApiClient()

from mcp.server import MCPServer


def register(mcp: MCPServer):
    @mcp.tool(
        **tool_config(
            "Find stations", "Searching for stations", "Searched for stations"
        )
    )
    @handle_errors
    def search_stations(query: str, limit: int = 3):
        """Search for public transit stations by name.

        Args:
            query: Station name or search term.
            limit: Maximum number of results.
        Returns:
            List of matches with name, ID and more information
        """
        response = client.get_geocode(query, limit=limit)
        filtered = [
            {
                k: v
                for k, v in item.items()
                if k in ["id", "name", "type", "level", "score", "importance", "areas"]
            }
            for item in response
        ]
        return filtered

    @mcp.tool(
        **tool_config(
            "Fetch station information",
            "Fetching station information",
            "Found station information",
        )
    )
    @handle_errors
    def get_station(station_id: str):
        """Gets information about a station.

        Args:
            station_id: The station ID, as returned by the 'search_stations' tool.
        """
        response = client.get_station(station_id)
        return response

    @mcp.tool(
        **tool_config(
            "Read station departures",
            "Reading station departures",
            "Got station departures",
        )
    )
    @handle_errors
    def get_departures(
        station_id: str,
        time: str | None = None,
        realtime_mode: str = "REALTIME",
        window: int = 3600,
        limit: int = 10,
        line: str | None = None,
    ):
        """Gets the departures from a station.

        Args:
            station_id: The station ID, as returned by the 'search_stations' tool.
            time: The starting timestamp for fetching departures, in ISO 8601 format (e.g., '2026-12-29T14:00:57Z').
            realtime_mode: The data retrieval mode ('REALTIME' or 'OFF'). 'REALTIME' fetches live data, while 'OFF' returns only scheduled timetable data.
            window: The duration in seconds for which to fetch departures.
            limit: The maximum number of results to return. Defaults to 10.
            line: Filter results by an exact line name (e.g., 'S2' or '56'). Case-insensitive. None returns all lines.
        """
        response = client.get_departures(
            station_id, time, realtime_mode, window, limit, line
        )
        return response

    @mcp.tool(
        **tool_config(
            "Read station arrivals",
            "Reading station arrivals",
            "Got station arrivals",
        )
    )
    @handle_errors
    def get_arrivals(
        station_id: str,
        time: str | None = None,
        realtime_mode: str = "REALTIME",
        window: int = 3600,
        limit: int = 10,
        line: str | None = None,
    ):
        """Gets the arrivals at a station.

        Args:
            station_id: The station ID, as returned by the 'search_stations' tool.
            time: The starting timestamp for fetching arrivals, in ISO 8601 format (e.g., '2026-12-29T14:00:57Z').
            realtime_mode: The data retrieval mode ('REALTIME' or 'OFF'). 'REALTIME' fetches live data, while 'OFF' returns only scheduled timetable data.
            window: The duration in seconds for which to fetch arrivals.
            limit: The maximum number of results to return. Defaults to 10.
            line: Filter results by an exact line name (e.g., 'S2' or '56'). Case-insensitive. None returns all lines.
        """
        response = client.get_arrivals(
            station_id, time, realtime_mode, window, limit, line
        )
        return response

    @mcp.tool(
        **tool_config(
            "Find nearby stations",
            "Finding nearby stations",
            "Found nearby stations",
        )
    )
    @handle_errors
    def get_nearby_stations(location: str, limit: int = 5):
        """Get nearby stations from a location.

        Args:
            location: The name or address of the location (e.g., 'Nuremberg Central Station').
            limit: The maximum number of stations to return.
        """
        response = client.get_nearby_stations(location, limit)
        return response
