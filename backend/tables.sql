INSERT INTO bike_types (id, type) VALUES
(NULL, 'Unknown'),
(0, 'Unknown'),
(1, 'City-/Trekking Bike'),
(2, 'Road Racing Bike'),
(3, 'E-Bike'),
(5, 'Cargo Bike'),
(6, 'Tandembike'),
(7, 'Mountainbike'),
(8, 'Other');



INSERT INTO incident_types (id, type) VALUES
(1, 'Overtaking too closely'),
(2, 'Vehicle parking'),
(3, 'Near turning accident'),
(4, 'Oncoming traffic'),
(5, 'Riding too close'),
(6, 'Near dooring'),
(7, 'Avoiding an obstacle'),
(8, 'Other');



party_mapping = {
    "i1": "Bus",
    "i2": "Bicycle",
    "i3": "Pedestrian",
    "i4": "Delivery van",
    "i5": "Truck",
    "i6": "Motorcycle",
    "i7": "Passenger car",
    "i8": "Taxi",
    "i9": "Other",
}

// Lines Data

UPDATE osm_lines
SET geom = ST_GeomFromText(geom, 4326);

UPDATE osm_lines
SET road_category = CASE
    WHEN highway IN ('residential', 'living_street', 'footway', 'cycleway', 'platform', 'pedestrian', 'steps', 'corridor') THEN 'Urban'
    WHEN highway IN ('track', 'bridleway', 'path', 'tertiary', 'secondary', 'unclassified') THEN 'Rural'
    WHEN highway IN ('motorway', 'motorway_link', 'trunk', 'trunk_link', 'primary', 'primary_link') THEN 'Motorway'
    ELSE NULL
END;

SELECT COUNT(*) FROM osm_lines;
SELECT * FROM osm_lines LIMIT 10;

SELECT * FROM osm_lines WHERE osm_id IS NULL OR geom IS NULL OR highway IS NULL;

CREATE INDEX idx_osm_lines_osm_id ON osm_lines (osm_id);
CREATE INDEX idx_osm_lines_highway ON osm_lines (highway);
CREATE INDEX idx_osm_lines_road_category ON osm_lines (road_category);
CREATE INDEX idx_osm_lines_geom ON osm_lines USING GIST (geom);

SELECT * FROM osm_lines
WHERE geom && ST_MakeEnvelope(9.5, 52.3, 9.8, 52.5, 4326);

SELECT * FROM osm_lines WHERE highway = 'residential';
SELECT * FROM osm_lines WHERE road_category = 'urban';

pg_dump -U postgres -d cyclist_routes -f cyclist_routes_backup.sql


