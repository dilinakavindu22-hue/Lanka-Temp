import os
import math
import random
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app)

# Predefined Major Origin Cities (in case geocoding fails or is mocked)
ORIGINS = {
    # Sri Lankan Hubs
    "colombo": {"name": "Colombo, Sri Lanka", "lat": 6.9271, "lon": 79.8612},
    "sri lanka": {"name": "Colombo, Sri Lanka", "lat": 6.9271, "lon": 79.8612},
    "jaffna": {"name": "Jaffna, Sri Lanka", "lat": 9.6615, "lon": 80.0122},
    "trincomalee": {"name": "Trincomalee, Sri Lanka", "lat": 8.5873, "lon": 81.2152},
    "galle": {"name": "Galle, Sri Lanka", "lat": 6.0535, "lon": 80.2210},
    "kandy": {"name": "Kandy, Sri Lanka", "lat": 7.2906, "lon": 80.6337},
    "batticaloa": {"name": "Batticaloa, Sri Lanka", "lat": 7.7171, "lon": 81.6924},
    "mattala": {"name": "Mattala, Sri Lanka", "lat": 6.2908, "lon": 81.1214},
}

# Predefined Destination Cities
DESTINATIONS = [
    {
        "name": "Nuwara Eliya", "lat": 6.9497, "lon": 80.7891,
        "desc": "A picturesque hill country town known as 'Little England' with tea estates, waterfalls, and a cool climate.",
        "temp_range": (8.0, 18.0)
    },
    {
        "name": "Horton Plains", "lat": 6.8028, "lon": 80.8028,
        "desc": "A high-altitude plateau covered by montane grasslands and cloud forests, featuring the precipitous 'World's End'.",
        "temp_range": (3.0, 12.0)
    },
    {
        "name": "Adam's Peak (Sri Pada)", "lat": 6.8096, "lon": 80.4994,
        "desc": "A sacred mountain peak revered by multiple religions, offering stunning sunrise views above the clouds.",
        "temp_range": (6.0, 16.0)
    },
    {
        "name": "Kandy", "lat": 7.2906, "lon": 80.6337,
        "desc": "The sacred hill capital of Sri Lanka, home to the Temple of the Sacred Tooth Relic and scenic Kandy Lake.",
        "temp_range": (16.0, 26.0)
    },
    {
        "name": "Ella", "lat": 6.8667, "lon": 81.0466,
        "desc": "A tourist-favorite mountain village famous for the Nine Arch Bridge, Ella Rock hikes, and green tea valleys.",
        "temp_range": (14.0, 24.0)
    },
    {
        "name": "Haputale", "lat": 6.7673, "lon": 80.9593,
        "desc": "A peaceful town perched on a cliff edge, offering dramatic views, pine forests, and misty tea valleys.",
        "temp_range": (10.0, 20.0)
    },
    {
        "name": "Colombo", "lat": 6.9271, "lon": 79.8612,
        "desc": "The oceanfront commercial capital, blending colonial history, modern skyscrapers, and vibrant street life.",
        "temp_range": (25.0, 32.0)
    },
    {
        "name": "Galle Fort", "lat": 6.0535, "lon": 80.2210,
        "desc": "A UNESCO-listed 16th-century Dutch Fort city on the south coast, with historic ramparts and narrow streets.",
        "temp_range": (24.0, 31.0)
    },
    {
        "name": "Jaffna", "lat": 9.6615, "lon": 80.0122,
        "desc": "The cultural heart of the north, famous for its majestic Hindu kovils, Palmyrah palms, and Jaffna Fort.",
        "temp_range": (25.0, 34.0)
    },
    {
        "name": "Trincomalee", "lat": 8.5873, "lon": 81.2152,
        "desc": "A historic harbor city on the northeast coast, renowned for Nilaveli beach, snorkeling, and whale watching.",
        "temp_range": (26.0, 35.0)
    },
    {
        "name": "Sigiriya", "lat": 7.9570, "lon": 80.7603,
        "desc": "The legendary ancient rock fortress rising 200m from the forest, featuring murals and water gardens.",
        "temp_range": (23.0, 33.0)
    },
    {
        "name": "Anuradhapura", "lat": 8.3114, "lon": 80.4037,
        "desc": "An ancient capital of Sri Lanka, home to ruins of massive brick stupas and sacred Buddhist shrines.",
        "temp_range": (24.0, 34.0)
    },
    {
        "name": "Polonnaruwa", "lat": 7.9403, "lon": 81.0028,
        "desc": "A medieval capital city preserved with magnificent ruins, stone carvings, and giant Buddha statues.",
        "temp_range": (24.0, 34.0)
    },
    {
        "name": "Mirissa", "lat": 5.9483, "lon": 80.4578,
        "desc": "A coastal town famous for golden beaches, surf breaks, whale watching tours, and Coconut Tree Hill.",
        "temp_range": (24.0, 31.0)
    },
    {
        "name": "Bentota", "lat": 6.4201, "lon": 79.9997,
        "desc": "A luxury beach resort town on the southwest coast, celebrated for water sports and tranquil lagoons.",
        "temp_range": (25.0, 31.0)
    },
    {
        "name": "Yala National Park", "lat": 6.3698, "lon": 81.5178,
        "desc": "A massive wildlife reserve hosting elephants, crocodiles, leopards, and diverse tropical birds.",
        "temp_range": (24.0, 33.0)
    },
    {
        "name": "Wilpattu National Park", "lat": 8.4358, "lon": 80.0078,
        "desc": "A wild park famous for its unique natural sand-rimmed lakes (villus), leopards, and sloth bears.",
        "temp_range": (24.0, 33.0)
    },
    {
        "name": "Arugam Bay", "lat": 6.8415, "lon": 81.8322,
        "desc": "A world-renowned surf point on the east coast, known for its laid-back vibe and point breaks.",
        "temp_range": (25.0, 35.0)
    },
    {
        "name": "Dambulla", "lat": 7.8596, "lon": 80.6521,
        "desc": "The historic Dambulla Cave Temple complex, housing ancient statues and wall paintings.",
        "temp_range": (23.0, 33.0)
    },
    {
        "name": "Hikkaduwa", "lat": 6.1395, "lon": 80.1061,
        "desc": "A popular west coast town known for marine parks, coral reefs, sea turtles, and active nightlife.",
        "temp_range": (25.0, 31.0)
    }
]

API_KEY = os.environ.get("OPENWEATHERMAP_API_KEY", "")
GOOGLE_MAPS_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two points in kilometers."""
    R = 6371.0  # Earth's radius in kilometers
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

def get_flight_hours(distance):
    """Estimate flight duration based on 850 km/h cruising speed, plus 0.5 hours taxiing/climbing."""
    if distance == 0:
        return 0.0
    return round((distance / 850.0) + 0.5, 1)

def geocode_city(city_name):
    """Geocode city name to lat/lon. Works with Live API or falls back to internal dictionary."""
    clean_name = city_name.strip().lower()
    
    # Check internal registry first
    if clean_name in ORIGINS:
        return ORIGINS[clean_name]
    
    # Try Live API if key is available
    if API_KEY:
        try:
            url = f"http://api.openweathermap.org/geo/1.0/direct?q={requests.utils.quote(city_name)}&limit=1&appid={API_KEY}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data:
                    res = data[0]
                    return {
                        "name": f"{res.get('name')}, {res.get('country')}",
                        "lat": res.get("lat"),
                        "lon": res.get("lon")
                    }
        except Exception as e:
            app.logger.error(f"Geocoding error: {e}")
            
    # Substring matching in our list of origins
    for key, val in ORIGINS.items():
        if clean_name in key or key in clean_name:
            return val
            
    # Try substring match in destinations as well
    for dest in DESTINATIONS:
        dest_clean = dest["name"].lower()
        if clean_name in dest_clean or dest_clean in clean_name:
            return {
                "name": dest["name"],
                "lat": dest["lat"],
                "lon": dest["lon"]
            }
            
    return None

def fetch_weather_live(dest):
    """Fetch live temperature for a destination city using OpenWeatherMap API."""
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={dest['lat']}&lon={dest['lon']}&units=metric&appid={API_KEY}"
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            data = res.json()
            return {
                "name": dest["name"],
                "lat": dest["lat"],
                "lon": dest["lon"],
                "desc": dest.get("desc", ""),
                "temp": round(data["main"]["temp"], 1),
                "weather_desc": data["weather"][0]["description"].capitalize(),
                "icon": data["weather"][0]["icon"]
            }
    except Exception as e:
        app.logger.error(f"Error fetching live weather for {dest['name']}: {e}")
    # Fallback to mock if API call fails
    return fetch_weather_mock(dest)

def fetch_weather_mock(dest):
    """Generate a realistic mock temperature for the destination."""
    min_temp, max_temp = dest.get("temp_range", (15.0, 25.0))
    # Generate a temperature that varies but stays in the realistic range
    temp = round(random.uniform(min_temp, max_temp), 1)
    
    # Derive description and icon code
    if temp <= 10.0:
        desc = "Light snow" if temp < 2 else "Clear sky"
        icon = "13d" if temp < 2 else "01d"
    elif temp >= 22.0:
        desc = "Sunny" if temp > 30 else "Few clouds"
        icon = "01d" if temp > 30 else "02d"
    else:
        desc = "Scattered clouds" if temp > 16 else "Light rain"
        icon = "03d" if temp > 16 else "10d"
        
    return {
        "name": dest["name"],
        "lat": dest["lat"],
        "lon": dest["lon"],
        "desc": dest.get("desc", ""),
        "temp": temp,
        "weather_desc": desc,
        "icon": icon
    }

@app.route('/')
def serve_index():
    """Serve the single page application."""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static assets."""
    return send_from_directory(app.static_folder, path)

@app.route('/api/cities', methods=['GET'])
def get_cities():
    """Return all supported destination cities."""
    return jsonify(DESTINATIONS)

@app.route('/api/recommend', methods=['GET'])
def recommend():
    """Filter and sort destinations based on weather preferences and departure city."""
    weather_pref = request.args.get("weather", "").lower()
    origin_name = request.args.get("origin", "London").strip()
    
    if weather_pref not in ["cold", "warm", "moderate"]:
        return jsonify({"error": "Weather parameter must be 'cold', 'warm', or 'moderate'."}), 400
        
    # Find origin coordinates
    origin_info = geocode_city(origin_name)
    if not origin_info:
        return jsonify({"error": f"Could not find or geocode origin city '{origin_name}'."}), 400
        
    weather_func = fetch_weather_live if API_KEY else fetch_weather_mock

    # Fetch weather for the origin city itself
    try:
        # Check if the origin matches one of our destinations to get its realistic temp range
        origin_dest_match = next((d for d in DESTINATIONS if d["name"].lower() in origin_info["name"].lower() or origin_info["name"].lower() in d["name"].lower()), None)
        origin_query_obj = origin_info.copy()
        if origin_dest_match:
            origin_query_obj["temp_range"] = origin_dest_match.get("temp_range", (15.0, 25.0))
        
        origin_weather = weather_func(origin_query_obj)
        origin_info["temp"] = origin_weather["temp"]
        origin_info["weather_desc"] = origin_weather["weather_desc"]
        origin_info["icon"] = origin_weather["icon"]
    except Exception as e:
        app.logger.error(f"Error fetching weather for origin: {e}")
        origin_info["temp"] = 25.0
        origin_info["weather_desc"] = "Sunny"
        origin_info["icon"] = "01d"

    # Fetch weather data for all destinations concurrently
    results = []
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(weather_func, dest): dest for dest in DESTINATIONS}
        for future in futures:
            try:
                results.append(future.result())
            except Exception as e:
                # Fallback to direct mock call in case of thread execution crash
                dest = futures[future]
                results.append(fetch_weather_mock(dest))
                
    # Filter destinations
    filtered = []
    for r in results:
        temp = r["temp"]
        matches = False
        if weather_pref == "cold" and temp <= 10.0:
            matches = True
        elif weather_pref == "warm" and temp >= 22.0:
            matches = True
        elif weather_pref == "moderate" and 10.0 < temp < 22.0:
            matches = True
            
        if matches:
            # Calculate straight-line distance
            dist = haversine_distance(origin_info["lat"], origin_info["lon"], r["lat"], r["lon"])
            r["origin"] = origin_info["name"]
            
            if dist > 1000.0:
                # Flight Mode (International)
                r["travel_mode"] = "flight"
                r["distance_km"] = round(dist)
                r["travel_hours"] = get_flight_hours(dist)
            else:
                # Drive Mode (Domestic/Local) - Default fallback
                r["travel_mode"] = "drive"
                road_dist = round(dist * 1.4)  # typical road distance factor in Sri Lanka
                # average road speed of 50 km/h in Sri Lanka due to hilly terrain and traffic
                drive_time = round((road_dist / 50.0) + 0.5, 1)
                r["distance_km"] = road_dist
                r["travel_hours"] = drive_time
                
            filtered.append(r)

    # Batch query Google Maps Distance Matrix for domestic drive destinations if key is configured
    drive_dests = [d for d in filtered if d.get("travel_mode") == "drive"]
    if drive_dests and GOOGLE_MAPS_KEY:
        try:
            destinations_str = "|".join([f"{d['lat']},{d['lon']}" for d in drive_dests])
            url = f"https://maps.googleapis.com/maps/api/distancematrix/json?origins={origin_info['lat']},{origin_info['lon']}&destinations={destinations_str}&key={GOOGLE_MAPS_KEY}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "OK" and data.get("rows"):
                    elements = data["rows"][0]["elements"]
                    for i, el in enumerate(elements):
                        if el.get("status") == "OK":
                            drive_dests[i]["distance_km"] = round(el["distance"]["value"] / 1000.0)
                            drive_dests[i]["travel_hours"] = round(el["duration"]["value"] / 3600.0, 1)
                            drive_dests[i]["travel_mode"] = "drive_real"
        except Exception as e:
            app.logger.error(f"Google Maps API error: {e}")
            
    # Sort destinations
    if weather_pref == "cold":
        # Cold: coldest first (ascending temperature)
        filtered.sort(key=lambda x: x["temp"])
    elif weather_pref == "warm":
        # Warm: warmest first (descending temperature)
        filtered.sort(key=lambda x: x["temp"], reverse=True)
    elif weather_pref == "moderate":
        # Moderate: closest to 16°C first
        filtered.sort(key=lambda x: abs(x["temp"] - 16.0))
        
    return jsonify({
        "mode": "live" if API_KEY else "mock",
        "origin": origin_info,
        "preference": weather_pref,
        "destinations": filtered
    })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    # Use thread-safe debug mode, default to 0.0.0.0 for network access
    app.run(host='0.0.0.0', port=port, debug=True)
