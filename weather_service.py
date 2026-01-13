import requests
import os

def get_weather(city: str, api_key: str):
    """
    Fetches the current weather for a given city using OpenWeatherMap API.
    """
    if not api_key:
        return "Error: API Key is missing. Please provide an OpenWeatherMap API key."
    
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"  # Get temperature in Celsius
    }
    
    try:
        response = requests.get(base_url, params=params)
        
        # If the city is not found, try a fallback by removing the first part of the query
        # e.g., "Malir Karachi" -> "Karachi"
        if response.status_code == 404 and " " in city:
            parts = city.split(" ", 1)
            fallback_city = parts[1]
            params["q"] = fallback_city
            response = requests.get(base_url, params=params)
            response.raise_for_status()
            data = response.json()
            is_fallback = True
        else:
            response.raise_for_status()
            data = response.json()
            fallback_city = city
            is_fallback = False
        
        weather_desc = data['weather'][0]['description']
        temp = data['main']['temp']
        feels_like = data['main']['feels_like']
        humidity = data['main']['humidity']
        wind_speed = data['wind']['speed']
        
        location_name = city.capitalize()
        if is_fallback:
            location_name = f"{fallback_city.capitalize()} (fallback from {city})"
            
        return (
            f"The current weather in {location_name} is {weather_desc}. "
            f"The temperature is {temp}°C, but it feels like {feels_like}°C. "
            f"Humidity is at {humidity}% and wind speed is {wind_speed} m/s."
        )
    except requests.exceptions.HTTPError as http_err:
        if response.status_code == 404:
            return f"Error: City '{city}' not found."
        elif response.status_code == 401:
            return "Error: Invalid API Key. Please check your OpenWeatherMap API key."
        else:
            return f"HTTP error occurred: {http_err}"
    except Exception as err:
        return f"An error occurred: {err}"

if __name__ == "__main__":
    # Test (requires API key)
    # print(get_weather("London", "YOUR_API_KEY"))
    pass
