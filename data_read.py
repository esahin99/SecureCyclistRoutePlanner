# Import necessary libraries
import osmnx as ox
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from shapely.geometry import Point

# Configure osmnx
ox.config(use_cache=True, log_console=True)

# Define the study area
place_name = "Konstanz, Germany"

# Step 1: Fetch the city boundary
city_boundary = ox.geocoder.geocode_to_gdf(place_name)

# Plot the city boundary
city_boundary.plot()
plt.title("City Boundary: Konstanz")

# Step 2: Fetch the road network for bike paths and roads
road_network = ox.graph_from_place(place_name, network_type="bike")

# Plot the road network
fig, ax = ox.plot_graph(road_network, bgcolor="white", node_color="red", edge_color="blue", node_size=10, edge_linewidth=0.5)

# Step 3: Convert the road network to GeoDataFrames
nodes, edges = ox.graph_to_gdfs(road_network)

# Filter for bike-friendly paths (e.g., cycleways or paths)
bike_edges = edges[edges["highway"].str.contains("cycleway|path", na=False)]

# Step 4: Load and process SimRa data
simra_file = "data/Konstanz-incidents/Konstanz-incidents.json"
simra_data_raw = pd.read_json(simra_file)

# Normalize nested SimRa data to flatten the features
simra_data_normalized = pd.json_normalize(simra_data_raw["features"])

# Extract coordinates from the geometry field
simra_data_normalized['longitude'] = simra_data_normalized['geometry.coordinates'].apply(lambda x: x[0])
simra_data_normalized['latitude'] = simra_data_normalized['geometry.coordinates'].apply(lambda x: x[1])

# Convert to GeoDataFrame
simra_data = gpd.GeoDataFrame(
    simra_data_normalized,
    geometry=gpd.points_from_xy(simra_data_normalized['longitude'], simra_data_normalized['latitude']),
    crs="EPSG:4326"
)

# Step 5: Ensure both datasets use the same CRS
bike_edges = bike_edges.to_crs("EPSG:4326")

# Step 6: Check for spatial overlap and plot the bike paths and SimRa incidents
fig, ax = plt.subplots(figsize=(12, 12))
bike_edges.plot(ax=ax, edgecolor="blue", linewidth=0.5, label="Bike Paths")
simra_data.plot(ax=ax, marker='o', color='green', markersize=5, label="SimRa Incidents")
plt.legend()
plt.title("Bike Paths and SimRa Incidents in Konstanz")
#plt.show()

# Step 7: Increase tolerance for spatial join (buffer bike paths)
bike_edges = bike_edges.copy()
bike_edges['geometry'] = bike_edges.geometry.buffer(0.0001)  # Adjust tolerance value if necessary

# Step 8: Perform spatial join to identify dangerous sections
dangerous_paths = gpd.sjoin(bike_edges, simra_data, how="inner", predicate="intersects")

# Check and fix bounds
print("Dangerous Paths Bounds:", dangerous_paths.total_bounds)
print("Number of dangerous paths:", len(dangerous_paths))
print("Bike Edges valid geometries:", bike_edges.is_valid.sum())
print("SimRa data valid geometries:", simra_data.is_valid.sum())
print("Bike edges CRS:", bike_edges.crs)
print("SimRa data CRS:", simra_data.crs)

# Handle invalid geometries and drop None geometries
dangerous_paths = dangerous_paths[dangerous_paths.geometry.is_valid]
dangerous_paths = dangerous_paths.dropna(subset=['geometry'])

# Ensure valid geometries
dangerous_paths["geometry"] = dangerous_paths.geometry.buffer(0)

# Step 9: Plot the results
fig, ax = plt.subplots(figsize=(12, 12))
bike_edges.plot(ax=ax, edgecolor="blue", linewidth=0.5, label="Bike Paths")
if not dangerous_paths.empty:
    dangerous_paths.plot(ax=ax, edgecolor="red", linewidth=1, label="Dangerous Sections")
else:
    print("No dangerous paths to plot.")
plt.legend()
plt.title("Bike Network with Dangerous Sections in Konstanz")
plt.show()

# Step 10: Save the dangerous paths for further analysis
if not dangerous_paths.empty:
    dangerous_paths.to_file("dangerous_paths.geojson", driver="GeoJSON")
else:
    print("No dangerous paths found to save.")
