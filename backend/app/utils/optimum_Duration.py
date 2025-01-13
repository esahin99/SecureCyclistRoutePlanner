def get_weights(is_urban, is_night):
    """
    Returns the safety and speed weights (w_s, w_f) based on whether the area is urban
    and whether it is nighttime.

    Parameters:
        is_urban (bool): True if the area is urban, False if rural.
        is_night (bool): True if it is nighttime, False otherwise.

    Returns:
        tuple: (w_s, w_f) - safety weight and speed weight.
    """
    if is_urban and is_night:
        return 0.8, 0.2
    elif is_urban and not is_night:
        return 0.7, 0.3
    elif not is_urban and is_night:
        return 0.6, 0.4
    elif not is_urban and not is_night:
        return 0.5, 0.5
    else:
        return "Invalid input."
    
def calculate_optimum_score(safety_score, travel_time, is_urban, is_night):
    """
    Calculates the optimum score based on safety and speed weights, safety score, and travel time.

    Parameters:
        safety_score (float): The safety score of the route (0 to 100).
        travel_time (float): The travel time for the route (in minutes).
        is_urban (bool): True if the area is urban, False if rural.
        is_night (bool): True if it is nighttime, False otherwise.

    Returns:
        float: The calculated optimum score (0 to 100).
    """
    # Get weights based on the conditions
    w_s, w_f = get_weights(is_urban, is_night)
    
    # Normalize travel time by taking its inverse
    normalized_travel_time = 1 / max(travel_time, 1)
    
    # Calculate the optimum score
    optimum_score = (w_s * safety_score * 10) + (w_f * normalized_travel_time * 100)
    
    return round(optimum_score)