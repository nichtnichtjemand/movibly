from providers import transitous

client = transitous.TransitousApiClient()


def register(mcp):
    @mcp.tool()
    def search_stations(query: str, limit: int = 3):
        """Search for public transit stations by name.

        Args:
            query: Station name or search term.
            limit: Maximum number of results.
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
