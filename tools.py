# tools.py
import datetime
import json


def get_current_time():
    """
    Returns the current date and time.
    A useful tool for an agent to be aware of the time.
    """
    print("  [Tool Executed]: get_current_time()")

    # Get current date and time
    now = datetime.datetime.now()

    # Format it into a nice string
    formatted_time = now.strftime("%Y-%m-%d %A, %I:%M %p")

    # Return it as a JSON string for consistency
    return json.dumps({"current_time": formatted_time})


def get_weather(city):
    """
    Gets the current weather for a specific city.

    Args:
        city (str): The name of the city (e.g., "San Francisco", "Colombo").
    """
    print(f"  [Tool Executed]: get_weather(city='{city}')")

    # --- FAKE DATA (for now) ---
    # In a real app, this is where you would call a real weather API
    # We will just return a mock response based on the city.

    # We'll use case-insensitive matching
    if city.lower() == "colombo":
        weather_data = {"city": "Colombo", "temperature_c": 31, "condition": "Sunny with clouds"}
    elif city.lower() == "tokyo":
        weather_data = {"city": "Tokyo", "temperature_c": 15, "condition": "Clear and cool"}
    else:
        weather_data = {"city": city, "temperature_c": "N/A", "condition": "No data available"}

    # Return the data as a JSON string
    return json.dumps(weather_data)


# --- Tool Registry (Very Important!) ---
# This is how our agent will discover its tools.
# We create a dictionary that maps a function's name to the function itself.

available_tools = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
}