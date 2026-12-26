"""Project: Weather Forecast and Air Quality Monitoring System
Description:
    Display current weather, 5-day weather forecast and
    Air Quality Index (AQI) using Open-Meteo APIs.
"""

import tkinter as tk
from tkinter import messagebox
import requests
import csv
import os
from datetime import datetime

# CONSTANTS
HISTORY_FILE = "weather_history.csv"

APP_TITLE = "Weather and AQI Application"
WINDOW_SIZE = "750x800"

BACKGROUND_COLOR = "#98a9b9"
FRAME_COLOR = "#263746"
TEXT_COLOR = "white"
TEMPERATURE_COLOR = "#f1c40f"

SEARCH_BUTTON_COLOR = "#3498db"
UNIT_BUTTON_COLOR = "#27ae60"
HISTORY_BUTTON_COLOR = "#e67e22"

FONT_FAMILY = "Arial"

GEOLOCATION_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
AQI_API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

REQUEST_TIMEOUT = 10
FORECAST_DAYS = 5

DEFAULT_UNIT = "C"

# GLOBAL VARIABLES

unit = DEFAULT_UNIT

weather_data = None
forecast_data = None
aqi_data = None
current_city = ""

# WEATHER CONDITIONS
WEATHER_CONDITIONS = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Foggy",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Heavy Drizzle",
    61: "Light Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Light Snow",
    73: "Moderate Snow",
    75: "Heavy Snow",
    80: "Rain Showers",
    81: "Moderate Showers",
    82: "Heavy Showers",
    95: "Thunderstorm",
    96: "Thunderstorm",
    99: "Heavy Thunderstorm"
}

# TEMPERATURE CONVERSION
def convert_temp(temp):
    """Convert temperature from Celsius to Fahrenheit.
    Args:
        temp (float): Temperature in Celsius.
    Returns:
        float: Converted temperature based on selected unit.
    """
    if unit == "F":
        return temp * 9 / 5 + 32
    return temp

# WEATHER CONDITION
def get_condition(code):
    """Get weather condition based on weather code.
    Args:
        code (int): Weather condition code received from API.
    Returns:
        str: Description of the weather condition.
    """
    return WEATHER_CONDITIONS.get(code, "Unknown")

# AQI STATUS
def get_aqi_status(aqi):
    """Determine air quality status based on AQI value.
    Args:
        aqi (int or float): US Air Quality Index value.
    Returns:
        tuple: AQI status and corresponding display color.
    """
    if aqi <= 50:
        return "Good", "#27ae60"
    elif aqi <= 100:
        return "Moderate", "#f1c40f"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "#e67e22"
    elif aqi <= 200:
        return "Unhealthy", "#e74c3c"
    elif aqi <= 300:
        return "Very Unhealthy", "#8e44ad"
    else:
        return "Hazardous", "#7e0023"

# FETCH WEATHER AND AQI INFORMATION
def get_weather():
    """Fetch weather forecast and AQI information for a city.
    Args:
        None.
    Returns:
        None: Updates weather, forecast and AQI data
        and displays the information in the GUI.
    """

    global weather_data, forecast_data, aqi_data, current_city

    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning("Warning", "Enter city name!")
        return

    try:
        # Get city coordinates
        geo_response = requests.get(
            GEOLOCATION_API_URL,
            params={"name": city, "count": 1},
            timeout=REQUEST_TIMEOUT
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        if not geo_data.get("results"):
            messagebox.showerror("Error", "City not found!")
            return

        location = geo_data["results"][0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        current_city = location["name"]

        # Get current weather and forecast information
        weather_response = requests.get(
            WEATHER_API_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "daily": (
                    "weather_code,temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "forecast_days": FORECAST_DAYS,
                "timezone": "auto"
            },
            timeout=REQUEST_TIMEOUT
        )

        weather_response.raise_for_status()

        data = weather_response.json()

        weather_data = data["current"]
        forecast_data = data["daily"]

        # Get air quality information
        aqi_response = requests.get(
            AQI_API_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "us_aqi,pm2_5,pm10",
                "timezone": "auto"
            },
            timeout=REQUEST_TIMEOUT
        )

        aqi_response.raise_for_status()

        aqi_result = aqi_response.json()
        aqi_data = aqi_result["current"]

        # Display city name
        city_label.config(
            text=f"{current_city}, {location.get('country', '')}"
        )

        # Display weather information
        display_weather()
        display_forecast()
        display_aqi()

        # Save weather search history
        save_history()

    except requests.exceptions.RequestException:
        messagebox.showerror(
            "Error",
            "Check your internet connection!"
        )

    except (KeyError, ValueError, IndexError, TypeError):
        messagebox.showerror(
            "Error",
            "Unable to get weather information!"
        )

# DISPLAY CURRENT WEATHER
def display_weather():
    """Display current weather information in the GUI.
    Args:
        None.
    Returns:
        None: Updates the current weather labels.
    """
    current_weather = weather_data

    temperature = convert_temp(
        current_weather["temperature_2m"]
    )

    feels = convert_temp(
        current_weather["apparent_temperature"]
    )

    temp_label.config(
        text=f"{temperature:.1f} °{unit}"
    )

    condition_label.config(
        text=get_condition(current_weather["weather_code"])
    )

    feels_label.config(
        text=f"Feels Like: {feels:.1f} °{unit}"
    )

    humidity_label.config(
        text=f"Humidity: {current_weather['relative_humidity_2m']}%"
    )

    wind_label.config(
        text=f"Wind Speed: {current_weather['wind_speed_10m']} km/h"
    )

    rain_label.config(
        text=f"Precipitation: {current_weather['precipitation']} mm"
    )

# DISPLAY AIR QUALITY INFORMATION
def display_aqi():
    """Display AQI, PM2.5 and PM10 information in the GUI.
    Args:
        None.
    Returns:
        None: Updates the air quality labels.
    """

    aqi = aqi_data["us_aqi"]
    pm25 = aqi_data["pm2_5"]
    pm10 = aqi_data["pm10"]
    status, color = get_aqi_status(aqi)

    aqi_label.config(
        text=f"US AQI: {aqi}"
    )

    status_label.config(
        text=f"Air Quality: {status}",
        fg=color
    )

    pm25_label.config(
        text=f"PM2.5: {pm25} µg/m³"
    )

    pm10_label.config(
        text=f"PM10: {pm10} µg/m³"
    )

# DISPLAY 5-DAY WEATHER FORECAST
def display_forecast():
    """Display the 5-day weather forecast in the GUI.
    Args:
        None.
    Returns:
        None: Creates forecast cards for the next five days.
    """

    # Remove previously displayed forecast cards
    for widget in forecast_frame.winfo_children():
        widget.destroy()

    daily_forecast = forecast_data

    # Display forecast for five days
    for i in range(FORECAST_DAYS):

        date = datetime.strptime(
            daily_forecast["time"][i],
            "%Y-%m-%d"
        )

        day = date.strftime("%a")

        maximum = convert_temp(
            daily_forecast["temperature_2m_max"][i]
        )

        minimum = convert_temp(
            daily_forecast["temperature_2m_min"][i]
        )

        condition = get_condition(
            daily_forecast["weather_code"][i]
        )

        day_frame = tk.Frame(
            forecast_frame,
            bg=FRAME_COLOR,
            padx=10,
            pady=10
        )

        day_frame.pack(side="left", padx=5)

        tk.Label(
            day_frame,
            text=day,
            bg=FRAME_COLOR,
            fg=TEXT_COLOR,
            font=(FONT_FAMILY, 11, "bold")
        ).pack()

        tk.Label(
            day_frame,
            text=condition,
            bg=FRAME_COLOR,
            fg=TEMPERATURE_COLOR,
            wraplength=85
        ).pack(pady=5)

        tk.Label(
            day_frame,
            text=f"Max: {maximum:.1f}°",
            bg=FRAME_COLOR,
            fg=TEXT_COLOR
        ).pack()

        tk.Label(
            day_frame,
            text=f"Min: {minimum:.1f}°",
            bg=FRAME_COLOR,
            fg=TEXT_COLOR
        ).pack()

        tk.Label(
            day_frame,
            text=f"Rain: {daily_forecast['precipitation_probability_max'][i]}%",
            bg=FRAME_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=5)

# CHANGE TEMPERATURE UNIT
def change_unit():
    """Switch temperature display between Celsius and Fahrenheit.
    Args:
        None.
    Returns:
        None: Updates current weather and forecast temperatures.
    """
    global unit
    unit = "F" if unit == "C" else "C"
    if weather_data:
        display_weather()
        display_forecast()

# SAVE WEATHER HISTORY
def save_history():
    """Save searched weather information into a CSV file.
    Args:
        None.
    Returns:
        None: Appends the current weather details to CSV history.
    """

    file_exists = os.path.exists(HISTORY_FILE)

    with open(HISTORY_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        # Create CSV headings if the file does not exist
        if not file_exists:
            writer.writerow([
                "Date",
                "City",
                "Temperature",
                "Condition"
            ])

        # Save current weather information
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            current_city,
            weather_data["temperature_2m"],
            get_condition(weather_data["weather_code"])
        ])

# VIEW WEATHER HISTORY
def view_history():
    """Read and display previously searched weather information.
    Args:
        None.
    Returns:
        None: Displays the last ten history records and header.
    """

    if not os.path.exists(HISTORY_FILE):
        messagebox.showinfo(
            "History",
            "No history available!"
        )
        return

    with open(HISTORY_FILE, "r") as file:

        history_rows = list(csv.reader(file))

    history = "\n".join(
        [", ".join(row) for row in history_rows[-11:]]
    )

    messagebox.showinfo(
        "Weather History",
        history
    )

# MAIN FUNCTION
def main():
    """Create and run the Weather and AQI application.
    Args:
        None.
    Returns:
        None: Creates the GUI and starts the Tkinter event loop.
    """

    global root
    global city_entry, city_label
    global temp_label, condition_label
    global feels_label, humidity_label
    global wind_label, rain_label
    global aqi_label, status_label
    global pm25_label, pm10_label
    global forecast_frame

    # CREATE MAIN WINDOW
    root = tk.Tk()
    root.title(APP_TITLE)
    root.geometry(WINDOW_SIZE)
    root.configure(bg=BACKGROUND_COLOR)

    # Heading
    tk.Label(
        root,
        text="WEATHER & AQI APP",
        font=(FONT_FAMILY, 23, "bold"),
        bg=BACKGROUND_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=20)

    # SEARCH SECTION
    search_frame = tk.Frame(
        root,
        bg=BACKGROUND_COLOR
    )
    search_frame.pack(pady=10)

    city_entry = tk.Entry(
        search_frame,
        font=(FONT_FAMILY, 14),
        width=22
    )
    city_entry.pack(side="left", padx=5)

    city_entry.bind(
        "<Return>",
        lambda event: get_weather()
    )

    tk.Button(
        search_frame,
        text="Search",
        command=get_weather,
        bg=SEARCH_BUTTON_COLOR,
        fg=TEXT_COLOR,
        font=(FONT_FAMILY, 11, "bold")
    ).pack(side="left", padx=5)

    # CITY NAME
    city_label = tk.Label(
        root,
        text="Search for a city",
        font=(FONT_FAMILY, 18, "bold"),
        bg=BACKGROUND_COLOR,
        fg=TEXT_COLOR
    )
    city_label.pack(pady=10)

    # TEMPERATURE
    temp_label = tk.Label(
        root,
        text="-- °C",
        font=(FONT_FAMILY, 40, "bold"),
        bg=BACKGROUND_COLOR,
        fg=TEMPERATURE_COLOR
    )
    temp_label.pack()

    # Weather condition
    condition_label = tk.Label(
        root,
        text="Weather information will appear here",
        font=(FONT_FAMILY, 14),
        bg=BACKGROUND_COLOR,
        fg=TEXT_COLOR
    )
    condition_label.pack(pady=10)

    # WEATHER DETAILS
    details_frame = tk.Frame(
        root,
        bg=FRAME_COLOR
    )

    details_frame.pack(
        fill="x",
        padx=25,
        pady=10
    )

    feels_label = tk.Label(
        details_frame,
        text="Feels Like: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )

    feels_label.pack(
        side="left",
        expand=True,
        pady=15
    )

    humidity_label = tk.Label(
        details_frame,
        text="Humidity: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )

    humidity_label.pack(
        side="left",
        expand=True
    )

    wind_label = tk.Label(
        details_frame,
        text="Wind Speed: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )

    wind_label.pack(
        side="left",
        expand=True
    )

    rain_label = tk.Label(
        details_frame,
        text="Precipitation: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )

    rain_label.pack(
        side="left",
        expand=True
    )

    # AQI SECTION
    aqi_frame = tk.Frame(
        root,
        bg=FRAME_COLOR
    )

    aqi_frame.pack(
        fill="x",
        padx=25,
        pady=10
    )

    tk.Label(
        aqi_frame,
        text="AIR QUALITY INDEX (AQI)",
        font=(FONT_FAMILY, 15, "bold"),
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=10)

    aqi_label = tk.Label(
        aqi_frame,
        text="US AQI: --",
        font=(FONT_FAMILY, 22, "bold"),
        bg=FRAME_COLOR,
        fg=TEMPERATURE_COLOR
    )
    aqi_label.pack()

    status_label = tk.Label(
        aqi_frame,
        text="Air Quality: --",
        font=(FONT_FAMILY, 13, "bold"),
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )
    status_label.pack(pady=5)

    pm25_label = tk.Label(
        aqi_frame,
        text="PM2.5: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )
    pm25_label.pack()

    pm10_label = tk.Label(
        aqi_frame,
        text="PM10: --",
        bg=FRAME_COLOR,
        fg=TEXT_COLOR
    )
    pm10_label.pack(pady=5)

    # 5-DAY FORECAST SECTION
    tk.Label(
        root,
        text="5-DAY WEATHER FORECAST",
        font=(FONT_FAMILY, 15, "bold"),
        bg=BACKGROUND_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=15)

    forecast_frame = tk.Frame(
        root,
        bg=BACKGROUND_COLOR
    )
    forecast_frame.pack(pady=5)

    # BUTTON SECTION
    button_frame = tk.Frame(
        root,
        bg=BACKGROUND_COLOR
    )
    button_frame.pack(pady=20)

    tk.Button(
        button_frame,
        text="Celsius / Fahrenheit",
        command=change_unit,
        bg=UNIT_BUTTON_COLOR,
        fg=TEXT_COLOR
    ).pack(side="left", padx=5)

    tk.Button(
        button_frame,
        text="View History",
        command=view_history,
        bg=HISTORY_BUTTON_COLOR,
        fg=TEXT_COLOR
    ).pack(side="left", padx=5)

    # Start Tkinter event loop
    root.mainloop()

# PROGRAM EXECUTION
if __name__ == "__main__":
    main()
