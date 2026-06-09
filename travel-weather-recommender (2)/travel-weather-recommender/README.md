# LankaTemp | Sri Lankan Travel Weather Recommender

A web-based service (API) and elegant dashboard that helps travellers decide where to go in Sri Lanka based on the current weather at potential destinations. 

Provide your weather preference (`cold`, `warm`, or `moderate`) and your departure point (e.g. Colombo, Jaffna, London). The service contacts OpenWeatherMap, filters matching places, and calculates travel times and actual distances dynamically.

## Features
- **Lanka-Centric Database**: Preloaded with 20 key holiday destinations across Sri Lanka, showcasing regional microclimates (like cold Nuwara Eliya vs. warm Trincomalee).
- **Hybrid Flight/Drive Calculations**:
  - **Drive Mode (Local)**: Automatically activates for domestic routes (≤ 1,000 km). Integrates Google Maps Distance Matrix API for road distances and drive times (with a winding-road fallback of $\text{Haversine} \times 1.4$ at $50\text{ km/h}$).
  - **Flight Mode (International)**: Activates for long-haul routes (> 1,000 km) using air distance and flight hours at $850\text{ km/h}$.
- **Departure Hub Weather**: Fetches and renders live weather, temperatures, and coordinates for the searched departure city.
- **Concurrence**: Fetches weather concurrently using thread pools for fast response times.
- **Premium User Interface**: Modern dark-mode dashboard featuring glassmorphic panels, animated cards, loading skeletons, and autocomplete origin searches.

---

## Running Locally

### Prerequisites
- **Python 3.12+**

### Step-by-Step Launch

1. **Open PowerShell/CMD in the project directory**:
   ```powershell
   cd C:\Users\Adil\.gemini\antigravity\scratch\travel-weather-recommender
   ```

2. **Activate the Virtual Environment**:
   * **PowerShell**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * **CMD**:
     ```cmd
     .venv\Scripts\activate.bat
     ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set Up API Keys**:
   Create a `.env` file (one has been pre-created for you) and add your API keys:
   ```env
   OPENWEATHERMAP_API_KEY=your_key_here
   GOOGLE_MAPS_API_KEY=your_key_here
   PORT=5000
   ```

5. **Run the Application**:
   ```bash
   python app.py
   ```

6. **Open in Browser**:
   Navigate to [http://localhost:5000](http://localhost:5000)

---

## API Endpoints

### 1. `GET /api/recommend`
Returns filtered and sorted Sri Lankan destinations matching the weather preference.

* **Parameters**:
  - `weather` (required): `cold` (temp ≤ 10°C), `warm` (temp ≥ 22°C), or `moderate` (10°C < temp < 22°C).
  - `origin` (optional, default: `Colombo`): Departure city name.

* **Example Call**:
  ```bash
  curl "http://localhost:5000/api/recommend?weather=moderate&origin=Colombo"
  ```

* **Example JSON Response**:
  ```json
  {
    "mode": "live",
    "origin": {
      "icon": "02d",
      "lat": 6.9271,
      "lon": 79.8612,
      "name": "Colombo, Sri Lanka",
      "temp": 29.2,
      "weather_desc": "Few clouds"
    },
    "preference": "moderate",
    "destinations": [
      {
        "name": "Nuwara Eliya",
        "lat": 6.9497,
        "lon": 80.7891,
        "desc": "A picturesque hill country town known as 'Little England' with tea estates, waterfalls, and a cool climate.",
        "temp": 12.4,
        "weather_desc": "Light rain",
        "icon": "10d",
        "distance_km": 143,
        "travel_hours": 3.4,
        "travel_mode": "drive",
        "origin": "Colombo, Sri Lanka"
      }
    ]
  }
  ```

### 2. `GET /api/cities`
Returns the predefined list of Sri Lankan travel destinations.
