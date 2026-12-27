# Weather Forecast and Air Quality Monitoring System

A Python desktop application built using Tkinter that displays current weather, a 5-day weather forecast, and Air Quality Index (AQI) information.

## Features
- Search weather by city name
- Display current temperature and weather conditions
- Show humidity, wind speed, and precipitation
- Display a 5-day weather forecast
- Show Air Quality Index (AQI)
- Display PM2.5 and PM10 values
- Switch between Celsius and Fahrenheit
- Save weather search history in a CSV file

## Technologies Used
- Python
- Tkinter
- Requests
- CSV
- Open-Meteo APIs

## Installation

Install the required library:

```bash
python -m pip install requests
```

## Run the Application

```bash
python weather_aqi.py
```

## APIs Used
- Open-Meteo Geocoding API
- Open-Meteo Weather Forecast API
- Open-Meteo Air Quality API

## How to Run the Project

## Requirements

### Software Requirements

- **Operating System:** Windows 10/11, Linux, or macOS
- **Python:** Python 3.10 or later
- **IDE:** Visual Studio Code or any Python IDE
- **Internet Connection:** Required to access Open-Meteo APIs
- **Git:** Required to clone the repository

## Python Libraries and Modules

| Library / Module | Version | Purpose |
|---|---|---|
| Python | 3.14.5 (development version) | Programming language |
| Tkinter | 8.6 (Tcl/Tk) | GUI development |
| Requests | 2.34.2 | Sending API requests |
| CSV | Built-in | Storing weather search history |
| JSON | Built-in | Handling API responses |

**Development Environment:**
- Operating System: Windows 11
- IDE: Visual Studio Code

**Note:** The versions mentioned above represent the development environment. Python 3.10 or later is the stated project requirement.
### APIs Used

- Open-Meteo Geocoding API
- Open-Meteo Weather Forecast API
- Open-Meteo Air Quality API

**Note:** An internet connection is required to retrieve real-time weather and air quality information.
### Steps

**1. Clone the repository**

```bash
git clone https://github.com/Sumitssh/Weather-App-using-API-.git
```

**2. Navigate to the project folder**

```bash
cd Weather-App-using-API-
```

**3. Install the required library**

```bash
python -m pip install requests
```

**4. Run the application**

```bash
python weather_aqi.py
```

### Running in GitHub Codespaces

Since this app uses Tkinter (a desktop GUI), it includes a `.devcontainer/devcontainer.json` setup with a virtual desktop so you can run it directly in GitHub:

1. Click **Code** → **Codespaces** → **Create codespace on main**.
2. Go to the **Ports** tab at the bottom, hover over port **6080**, and click the **globe icon** to open the virtual desktop in a new tab.
3. Click **Connect** and enter the password `vscode`.
4. Switch back to the Codespace **Terminal** and run:
   ```bash
   python weather_aqi.py