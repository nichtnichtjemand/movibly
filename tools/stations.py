from providers import transitous

client = transitous.TransitousApiClient()


def register(mcp):
    @mcp.tool()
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

    @mcp.tool()
    def get_station(query: str):
        """Gets information about a station.

        Args:
            query: The ID of the station, as found with the 'search_stations' tool.
        """
        response = client.get_station(query)
        return response
