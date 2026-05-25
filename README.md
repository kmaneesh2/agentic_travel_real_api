# Agentic Travel Mesh — ADK + A2A + Real APIs + Nice Streamlit UI

Enterprise-style multi-agent travel planner using a Host Agent plus independent remote agents for flights, hotels and activities.

## What is included

- Host Agent orchestrator
- Independent Airline, Hotel and Activity agents
- A2A-style endpoints:
  - `/.well-known/agent.json`
  - `/message/send`
- Real API integrations:
  - Flights: Duffel API
  - Hotels: Geoapify Places API, with OpenStreetMap Overpass fallback
  - Activities: OpenTripMap, with Wikipedia GeoSearch fallback
  - Geocoding/weather: Open-Meteo
- Polished Streamlit UI with tabs, cards, metrics and debug JSON
- Docker Compose
- OpenTelemetry hooks and Jaeger container
- Tests

## Architecture

```text
Streamlit UI
   |
   v
Host Agent / Orchestrator :10000
   |
   | A2A-style message/send
   v
+---------------------+--------------------+----------------------+
| Airline Agent :10001| Hotel Agent :10002 | Activity Agent :10003|
| Duffel API          | Geoapify/Overpass  | OpenTripMap/Wikipedia|
+---------------------+--------------------+----------------------+
   |
   v
Real external APIs + OpenTelemetry/Jaeger
```

## Get API keys

### Duffel
Create an account and copy an access token from the Duffel dashboard. Use test mode while developing.

```env
DUFFEL_ACCESS_TOKEN=your_duffel_token
```

### Geoapify
1. Go to Geoapify.
2. Create a free account.
3. Open the dashboard.
4. Copy your API key.

```env
GEOAPIFY_API_KEY=your_geoapify_key
```

### OpenTripMap
1. Go to OpenTripMap.
2. Create a free API key.
3. Copy it into `.env`.

```env
OPENTRIPMAP_API_KEY=your_opentripmap_key
```

Open-Meteo does not require an API key.

## Environment

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Recommended `.env` for Docker:

```env
ADK_MODEL=gemini-2.5-flash
GOOGLE_API_KEY=

HOST_AGENT_URL=http://host-agent:10000
AIRLINE_AGENT_URL=http://airline-agent:10001
HOTEL_AGENT_URL=http://hotel-agent:10002
ACTIVITY_AGENT_URL=http://activity-agent:10003

DUFFEL_ACCESS_TOKEN=your_duffel_token
GEOAPIFY_API_KEY=your_geoapify_key
OPENTRIPMAP_API_KEY=your_opentripmap_key

ENABLE_OTEL=false
OTEL_EXPORTER_OTLP_ENDPOINT=http://jaeger:4318
OTEL_SERVICE_NAME=agentic-travel-mesh-real-api
```

For local non-Docker runs, use `localhost` URLs instead.

## Run with Docker

```bash
docker compose up --build
```

Open:

- Streamlit UI: `http://localhost:8501`
- Host API: `http://localhost:10000/docs`
- Jaeger UI: `http://localhost:16686`

## Run locally with uv

```bash
uv sync

uv run uvicorn travel_mesh.airline_agent.server:app --host 0.0.0.0 --port 10001
uv run uvicorn travel_mesh.hotel_agent.server:app --host 0.0.0.0 --port 10002
uv run uvicorn travel_mesh.activity_agent.server:app --host 0.0.0.0 --port 10003
uv run uvicorn travel_mesh.host_agent.server:app --host 0.0.0.0 --port 10000
uv run streamlit run src/travel_mesh/ui/streamlit_app.py
```

## Test host API

```bash
curl -X POST http://localhost:10000/plan-trip \
  -H "Content-Type: application/json" \
  -d '{
    "origin":"PHX",
    "destination":"LHR",
    "departure_date":"2026-07-10",
    "return_date":"2026-07-17",
    "adults":1,
    "interests":["interesting_places","museums","foods"]
  }'
```

## Notes

- Duffel works best with IATA airport codes.
- Hotel/activity agents geocode the destination city first using Open-Meteo.
- Geoapify and OpenTripMap are strongly recommended for richer UI data.
- If keys are missing, the project uses real public fallback APIs where possible; it does not use hardcoded mock travel data.
