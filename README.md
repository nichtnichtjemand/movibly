# Movibly
An MCP server for public transport.
## Usage
You can use it either with directly installing the plugin or adding the MCP server to ChatGPT:
### Plugin (only in the desktop app)
1. Clone the repository
2. Zip `plugin/`
3. Navigate to [ChatGPT](https://chatgpt.com/plugins)
4. Click on `Add` -> `Upload plugin archive`
5. Upload the `plugin.zip`
6. Test it
### MCP server
1. Navigate to [ChatGPT](https://chatgpt.com/plugins)
2. Click on `Add` -> `Add custom MCP server`
3. Upload the [icon](plugin/assets/logo.png)
4. Fill in the blanks as following:

| Field | Content |
| --- | --- |
| Name | Movibly |
| Description | Movibly brings public transport to ChatGPT with real-time departures and arrivals, journey planning, station discovery, trip details, and live journey updates. Powered by Transitous. |
| Connection type | Server URL |
| Connection | https://movibly.nichtnichtjemand.hackclub.app/mcp |
| Authentication | No authentication |

5. Accept and install
6. Test it

## Available Tools
These tools are available for the AI:
- `plan_journey`: Plan a journey.
- `refresh_journey`: Refresh information about a journey.
- `get_trip_details`: Get information about a trip.
- `search_stations`: Search for public transit stations by name.
- `get_nearby_stations`: Get nearby stations from a location.
- `get_station`: Get information about a station.
- `get_departures`: Get the departures from a station.
- `get_arrivals`: Get the arrivals at a station.

## Example Prompts
Here are some example prompts:

- **Journey planning:** *"How do I get from Zurich HB to Bern tomorrow around 9 AM?"*
- **Real-time departures:** *"Show me the next live departures from Vienna Hauptbahnhof."*
- **Station discovery:** *"Which public transport stations are near Gare du Nord in Paris?"*
- **Trip details & live status:** *"Is the Eurostar 9014 currently on time, and what are its upcoming stops?"*

## Attribution
- Public transport data is powered by [Transitous](https://transitous.org/) using the [MOTIS](https://motis-project.de) routing engine.
- Timetable data and map information are provided by various open data sources and contributors — see [Transitous Sources](https://transitous.org/sources/) and [OpenStreetMap](https://openstreetmap.org) for full licensing and attribution details.

## License
Movibly is licensed under the [MIT License](LICENSE).

## Contributing
Feel free to create issues or PRs! I'm happy about every contribution.
