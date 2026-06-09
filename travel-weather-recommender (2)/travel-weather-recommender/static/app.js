document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const form = document.getElementById('recommend-form');
    const searchBtn = document.getElementById('search-btn');
    const originInput = document.getElementById('origin-input');
    const suggestionsList = document.getElementById('autocomplete-suggestions');
    const apiBadge = document.getElementById('api-mode-badge');
    const resultsTitle = document.getElementById('results-title');
    const resultsCount = document.getElementById('results-count');
    const destinationsGrid = document.getElementById('destinations-grid');
    const loader = document.getElementById('loader');
    const errorContainer = document.getElementById('error-container');
    const errorTitle = document.getElementById('error-title');
    const errorDesc = document.getElementById('error-desc');
    const originDetailsContainer = document.getElementById('origin-details-container');

    const PREDEFINED_ORIGINS = [
        "Colombo, Sri Lanka",
        "Jaffna, Sri Lanka",
        "Trincomalee, Sri Lanka",
        "Galle, Sri Lanka",
        "Kandy, Sri Lanka",
        "Batticaloa, Sri Lanka",
        "Mattala, Sri Lanka"
    ];

    // Autocomplete Logic
    originInput.addEventListener('input', () => {
        const query = originInput.value.trim().toLowerCase();
        suggestionsList.innerHTML = '';
        
        if (!query) {
            suggestionsList.classList.add('hidden');
            return;
        }

        const matches = PREDEFINED_ORIGINS.filter(city => 
            city.toLowerCase().includes(query)
        );

        if (matches.length === 0) {
            suggestionsList.classList.add('hidden');
            return;
        }

        matches.forEach(match => {
            const item = document.createElement('div');
            item.className = 'autocomplete-item';
            item.textContent = match;
            item.addEventListener('click', () => {
                // Remove country suffix for simpler input display if wanted, or use full name
                originInput.value = match.split(',')[0];
                suggestionsList.classList.add('hidden');
            });
            suggestionsList.appendChild(item);
        });

        suggestionsList.classList.remove('hidden');
    });

    // Close suggestions list on clicking outside
    document.addEventListener('click', (e) => {
        if (e.target !== originInput && e.target !== suggestionsList) {
            suggestionsList.classList.add('hidden');
        }
    });

    // Fetch Recommendations function
    async function getRecommendations() {
        const selectedWeatherEl = document.querySelector('input[name="weather"]:checked');
        if (!selectedWeatherEl) return;
        
        const weather = selectedWeatherEl.value;
        const origin = originInput.value.trim();

        if (!origin) {
            showError("Input Required", "Please enter a departure city.");
            return;
        }

        // Show loading state
        loader.classList.remove('hidden');
        destinationsGrid.classList.add('hidden');
        originDetailsContainer.classList.add('hidden');
        errorContainer.classList.add('hidden');
        searchBtn.disabled = true;
        searchBtn.classList.add('loading');

        try {
            const response = await fetch(`/api/recommend?weather=${encodeURIComponent(weather)}&origin=${encodeURIComponent(origin)}`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "An error occurred while fetching recommendations.");
            }

            renderRecommendations(data);
        } catch (error) {
            showError("Recommendation Error", error.message);
        } finally {
            // Hide loading state
            loader.classList.add('hidden');
            searchBtn.disabled = false;
            searchBtn.classList.remove('loading');
        }
    }

    // Render Recommendations to the Grid
    function renderRecommendations(data) {
        const { mode, origin, preference, destinations } = data;

        // Render origin details
        if (origin && origin.temp !== undefined) {
            const latDir = origin.lat >= 0 ? 'N' : 'S';
            const lonDir = origin.lon >= 0 ? 'E' : 'W';
            const coordsStr = `${Math.abs(origin.lat).toFixed(2)}°${latDir}, ${Math.abs(origin.lon).toFixed(2)}°${lonDir}`;
            const iconUrl = `https://openweathermap.org/img/wn/${origin.icon}@2x.png`;
            
            originDetailsContainer.innerHTML = `
                <div class="card glass-panel origin-details-card">
                    <div class="origin-header-info">
                        <span class="hub-label">Departure Hub Details</span>
                        <h3 class="hub-name">${origin.name}</h3>
                        <span class="hub-coords">${coordsStr}</span>
                    </div>
                    <div class="origin-weather-info">
                        <img src="${iconUrl}" alt="${origin.weather_desc}" class="origin-weather-icon" onerror="this.style.display='none'">
                        <div class="origin-temp-box">
                            <span class="origin-temp">${Math.round(origin.temp)}°C</span>
                            <span class="origin-desc">${origin.weather_desc}</span>
                        </div>
                    </div>
                </div>
            `;
            originDetailsContainer.classList.remove('hidden');
        } else {
            originDetailsContainer.classList.add('hidden');
        }

        // Update API mode badge
        if (mode === "live") {
            apiBadge.textContent = "Live Weather Mode";
            apiBadge.className = "badge badge-live";
        } else {
            apiBadge.textContent = "Simulated Weather Engine";
            apiBadge.className = "badge badge-mock";
        }

        // Set layout title & count
        const capitalizedPref = preference.charAt(0).toUpperCase() + preference.slice(1);
        resultsTitle.textContent = `${capitalizedPref} Destinations from ${origin.name.split(',')[0]}`;
        resultsCount.textContent = `${destinations.length} destination${destinations.length === 1 ? '' : 's'} match your mood`;

        destinationsGrid.innerHTML = '';

        if (destinations.length === 0) {
            destinationsGrid.innerHTML = `
                <div class="empty-state">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" class="empty-icon">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M2.25 15a4.5 4.5 0 004.5 4.5H18a3.75 3.75 0 001.332-7.257 3 3 0 00-3.758-3.848 5.25 5.25 0 00-10.233 2.33A4.502 4.502 0 002.25 15z" />
                    </svg>
                    <h3>No destinations match right now</h3>
                    <p>It looks like none of our destinations meet the temperature requirement of <b>${preference}</b> (${getThresholdText(preference)}) at this exact moment. Try selecting a different weather preference!</p>
                </div>
            `;
            destinationsGrid.classList.remove('hidden');
            return;
        }

        // Inject cards with cascading animation delays
        destinations.forEach((dest, index) => {
            const card = document.createElement('div');
            card.className = `card glass-panel dest-card ${preference}-theme`;
            card.style.animationDelay = `${index * 55}ms`;

            // Weather icon source
            // OWM icon format: http://openweathermap.org/img/wn/10d@2x.png
            const iconUrl = `https://openweathermap.org/img/wn/${dest.icon}@2x.png`;

            // Format coordinates
            const latDir = dest.lat >= 0 ? 'N' : 'S';
            const lonDir = dest.lon >= 0 ? 'E' : 'W';
            const coordsStr = `${Math.abs(dest.lat).toFixed(1)}°${latDir}, ${Math.abs(dest.lon).toFixed(1)}°${lonDir}`;

            // Check travel mode details
            const isFlight = dest.travel_mode === "flight";
            const isRealDrive = dest.travel_mode === "drive_real";
            const travelTimeStr = dest.travel_hours === 0 ? "Departure Hub" : `${dest.travel_hours} hrs`;
            
            // Labels based on travel mode
            let travelLabel = "Est. Flight";
            let distanceLabel = "Air Distance / Coords";
            if (!isFlight) {
                travelLabel = isRealDrive ? "Est. Drive (Live)" : "Est. Drive (Est.)";
                distanceLabel = isRealDrive ? "Road Distance" : "Road Distance (Est.)";
            }

            // Icons based on travel mode
            const travelIconSvg = isFlight 
                ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                       <path stroke-linecap="round" stroke-linejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" />
                   </svg>`
                : `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                       <path stroke-linecap="round" stroke-linejoin="round" d="M19 13.5A1.5 1.5 0 0 0 17.5 12h-11A1.5 1.5 0 0 0 5 13.5v3.25h14v-3.25zM5.5 12l2.25-5.25A1.5 1.5 0 0 1 9.125 6h5.75a1.5 1.5 0 0 1 1.375.75L18.5 12m-13 4.75v1.5a.75.75 0 0 0 .75.75h.75a.75.75 0 0 0 .75-.75v-1.5h10.5v1.5a.75.75 0 0 0 .75.75h.75a.75.75 0 0 0 .75-.75v-1.5M7.5 14.5a.5.5 0 1 1-1 0 .5.5 0 0 1 1 0zm10 0a.5.5 0 1 1-1 0 .5.5 0 0 1 1 0z" />
                   </svg>`;

            card.innerHTML = `
                <div class="dest-weather-section">
                    <div class="weather-badge">
                        <img src="${iconUrl}" alt="${dest.weather_desc}" onerror="this.style.display='none'">
                        <span>${dest.weather_desc}</span>
                    </div>
                    <div class="dest-temp">${Math.round(dest.temp)}°C</div>
                </div>
                <div class="dest-info">
                    <h3>${dest.name}</h3>
                    <p class="dest-desc">${dest.desc}</p>
                </div>
                <div class="ticket-footer">
                    <div class="flight-info">
                        <span class="flight-label">${travelLabel}</span>
                        <span class="flight-value">
                            ${travelIconSvg}
                            ${travelTimeStr}
                        </span>
                    </div>
                    <div class="distance-info">
                        <span class="distance-label">${distanceLabel}</span>
                        <span class="distance-value">${dest.distance_km.toLocaleString()} km | ${coordsStr}</span>
                    </div>
                </div>
            `;

            destinationsGrid.appendChild(card);
        });

        destinationsGrid.classList.remove('hidden');
    }

    // Helper: threshold descriptions
    function getThresholdText(preference) {
        if (preference === 'cold') return '≤ 10°C';
        if (preference === 'warm') return '≥ 22°C';
        return 'between 10°C and 22°C';
    }

    // Helper: Display errors
    function showError(title, message) {
        errorTitle.textContent = title;
        errorDesc.textContent = message;
        errorContainer.classList.remove('hidden');
        destinationsGrid.classList.add('hidden');
        originDetailsContainer.classList.add('hidden');
    }

    // Event Listeners
    searchBtn.addEventListener('click', getRecommendations);
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        getRecommendations();
    });

    // Run search on page load to fill the dashboard instantly
    getRecommendations();
});
