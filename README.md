# 🚲 Secure Cyclist Route Planner

A web app for planning cycling routes in Hannover, Germany, and exploring where cyclists have reported dangerous situations.

Pick two points on the map to get a cycling route with distance, duration and turn-by-turn directions. The backend also includes a safety score that combines reported incidents, road type, lighting, weather and traffic.

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Python%203.12-000000?logo=flask&logoColor=white)
![PostGIS](https://img.shields.io/badge/PostgreSQL%2015-PostGIS%203.3-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

![Cycling route across Hannover with turn-by-turn directions](docs/screenshot.png)

## Features

| Feature | Status |
|---|---|
| Choose start and end points on an interactive map | ✅ Available |
| Cycling route with distance, duration and directions | ✅ Available |
| Incident map with clustered, color-coded markers | 🗄️ Needs a populated database |
| Safety score for a trip (API only) | 🗄️ Needs a populated database |
| Travel time estimate based on local bike usage data (API only) | 🗄️ Needs a populated database |
| Routing that picks the safest route | 🚧 Planned |

> The route shown on the map is currently openrouteservice's recommended cycling route. It is not yet chosen by safety score.

## Architecture

```mermaid
flowchart LR
    U[Browser] --> F[React + Leaflet<br/>localhost:3000]
    F --> B[Flask API<br/>localhost:5001]
    B --> D[(PostgreSQL + PostGIS)]
    B --> O[openrouteservice API]
    B -.-> G[Google Directions API]
    B --> W[OpenWeatherMap API]
```

| Layer | Technologies |
|---|---|
| Frontend | React 18, React Leaflet, Webpack 5 |
| Backend | Python 3.12, Flask, psycopg2 |
| Database | PostgreSQL 15, PostGIS 3.3 |
| External services | openrouteservice, OpenWeatherMap, Google Directions API (optional), OpenStreetMap tiles |

## Getting started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- A free [openrouteservice](https://openrouteservice.org/) API key, used for routing
- An [OpenWeatherMap](https://openweathermap.org/api) API key, used by the safety score
- Optional: a Google Maps API key with the Directions API enabled, used for traffic data and `/calculate_duration`

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/esahin99/SecureCyclistRoutePlanner.git
   cd SecureCyclistRoutePlanner
   ```

2. Create a file named `.env` in the project root:

   ```env
   ORS_API_KEY=your_openrouteservice_key
   WEATHER_API_KEY=your_openweathermap_key
   GOOGLE_MAPS_API_KEY=your_google_maps_key
   ```

   Never commit this file.

3. Build and start the app:

   ```bash
   docker-compose up --build
   ```

4. Open **http://localhost:3000**.

To stop the app, press `Ctrl+C` or run `docker-compose down`.

After changing frontend packages, rebuild with `docker-compose up --build -V`.

## Usage

1. Click the map to set the start point (red marker).
2. Click again to set the destination (blue marker).
3. Select **Calculate the fastest Route**.
4. Select **Show Direction** to see the individual steps.
5. Select **Load Incidents** to show reported incidents. This needs a populated database.
6. Select **✖** on the map to start over.

## Database

A new installation starts with an empty PostGIS database. Route planning works without any data, but incidents, safety scores and local travel time estimates need these tables:

| Table | Contents |
|---|---|
| `simra_incidents` | Reported incidents, with location and type |
| `incident_types` | Incident categories and severity weights |
| `party_types` | Road users involved in each incident |
| `osm_lines` | OpenStreetMap roads, with category and lighting |
| `road_weights` | Risk weights by area type and month |
| `bike_usage` | Relative cycling speed by road segment and month |

The repository does not yet include an automated import. The prepared CSV files are in `data/`, and `backend/tables.sql` contains notes and helper queries. It is not a complete setup script.

If you have a plain SQL dump of the project database, start the app and restore the dump with:

```bash
docker-compose exec -T db psql -U postgres -d cyclist_routes < your_dump.sql
```

## API

The API runs at `http://localhost:5001`.

| Method | Endpoint | Description | Needs database |
|---|---|---|---|
| `POST` | `/shortest_path` | Cycling route, directions and encoded polyline | No |
| `GET` | `/simra_incidents` | All reported incidents | Yes |
| `POST` | `/calculate_safety` | Safety score, weather and traffic data | Yes |
| `POST` | `/calculate_duration` | Travel time from Google and local bike usage data | Yes |

`/shortest_path` takes coordinates as `[longitude, latitude]`:

```bash
curl -X POST http://localhost:5001/shortest_path \
  -H "Content-Type: application/json" \
  -d '{"start_point": [9.7320, 52.3759], "end_point": [9.7706, 52.3976]}'
```

`/calculate_safety` and `/calculate_duration` take them as `"latitude,longitude"`:

```bash
curl -X POST http://localhost:5001/calculate_safety \
  -H "Content-Type: application/json" \
  -d '{"origin": "52.3759,9.7320", "destination": "52.3976,9.7706"}'
```

## How the safety score works

The score ranges from 0 to 100, and higher means safer. It is based on penalties for:

- **Incidents:** severity, whether the cyclist found the situation scary, and the road users involved
- **Road type:** a risk weight for the type of area and the current month
- **Darkness:** unlit roads between sunset and sunrise
- **Weather:** rain and wind speed
- **Traffic:** the current delay compared with normal travel time

The score currently looks at incidents along a straight line between the two points, not along the actual route. Treat it as experimental, and not as safety advice.

## Project structure

```text
.
├── backend/
│   ├── app/
│   │   ├── routes/         # API endpoints
│   │   └── utils/          # Database, scoring and external APIs
│   ├── Dockerfile
│   └── requirements.txt
├── data/                   # Prepared CSV datasets
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/     # Map and legend
│   │   └── App.js
│   ├── Dockerfile
│   └── webpack.config.js
└── docker-compose.yaml
```

## Troubleshooting

| Problem | What to check |
|---|---|
| No route is found | Check `ORS_API_KEY` in `.env`, then look for `Routing error` in the backend log |
| `webpack: not found` | Run `docker-compose up --build -V` |
| No incidents appear | The database is probably empty (see [Database](#database)) |
| `http://localhost:5001` shows a 404 | This is expected: the API has no home page. Open port 3000 instead |

## Roadmap

- [ ] Automated database setup and data import
- [ ] Safety score calculated along the actual route
- [ ] Comparison of several routes to recommend the safest one
- [ ] Safety score shown in the web interface

## Data sources

- [SimRa](https://simra-project.github.io/): reported cycling incidents
- Bike Citizens: bike usage data
- [openrouteservice](https://openrouteservice.org/) by HeiGIT: cycling routes
- [OpenStreetMap](https://www.openstreetmap.org/copyright): map tiles and road data, © OpenStreetMap contributors

## Authors

- [Emre Sahin](https://github.com/esahin99)
- Arda Küçükler
- Funda Yıldız Aydın
