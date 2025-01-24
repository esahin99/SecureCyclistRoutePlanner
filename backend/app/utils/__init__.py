from .database import get_db_connection
from .duration import calculate_internal_duration
from .external_apis import get_traffic_data, get_weather_data
from .safety_score import compute_safety_score
from .database import get_simra_incidents

# Expose utility functions for easy import
__all__ = [
    "get_db_connection",
    "calculate_internal_duration",
    "get_traffic_score",
    "get_weather_score",
    "compute_safety_score",
    "get_simra_incidents"
]
