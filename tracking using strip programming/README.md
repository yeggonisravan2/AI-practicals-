# RouteOps — Intelligent Fleet Dispatch & Routing System

A web-based fleet routing and vehicle dispatch simulator built with **Python (Flask)** and **Leaflet.js**. RouteOps combines **STRIPS-style goal tracking** with **Uniform Cost Search (UCS)** over a Haversine-weighted graph to compute the shortest path from an origin to a destination through any number of required intermediate waypoints.

---

## Features

- **STRIPS + Uniform Cost Search (UCS):** Finds the minimum-distance route that satisfies all intermediate waypoint goals before reaching the final destination.
- **Real-World Distance Calculation:** Uses the Haversine formula to compute accurate great-circle distances (in meters) between coordinates.
- **Interactive Dispatch Map:** Click anywhere on the map to register warehouses, hubs, or delivery points with custom color-coded markers.
- **Waypoint Selection Chips:** Toggle intermediate stops with one click, swap origin/destination endpoints, or load a sample hub network for quick testing.
- **Live Telemetry & Manifest:** Displays total distance (km), estimated transit time, stop count, and a live step-by-step itinerary that updates as the vehicle travels.
- **Directional Vehicle Animation:** Smooth frame-by-frame vehicle movement with heading rotation along each route leg.
- **Zero API Key Map Tiles:** Uses OpenStreetMap and Esri Light Gray Canvas tiles out of the box.

---

## Tech Stack

- **Backend:** Python 3, Flask, `heapq`, `math`
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Leaflet.js
- **Map Tiles:** OpenStreetMap & Esri World Light Gray Base

---

## Project Structure

```text
routeops/
├── app.py
└── templates/
    └── index.html