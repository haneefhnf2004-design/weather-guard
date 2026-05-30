# Design Document: WeatherGuard – Smart Weather and Disaster Intelligence Platform

## Overview

WeatherGuard is a full-stack Django web application that aggregates real-time weather data, natural disaster events, historical climate statistics, and AI-assisted travel recommendations into a single, cohesive platform. It is designed for travelers, outdoor enthusiasts, emergency responders, and general users who need reliable, actionable weather and disaster intelligence.

The platform is built on Django 4.x with Django REST Framework for the API layer, PostgreSQL as the primary database, and a modern frontend using Bootstrap 5, Leaflet.js, and Chart.js. External data is sourced from OpenWeatherMap, WeatherAPI.com, USGS Earthquake API, NASA FIRMS, and GDACS. All external API keys are stored in environment variables and loaded via `python-decouple`.

### Key Design Goals

- **Reliability**: Cache all external API responses; serve stale data with a warning rather than failing.
- **Security**: CSRF protection, rate limiting, input validation, and environment-variable-based secrets.
- **Performance**: 10-minute weather cache TTL, lazy-loaded map tiles, paginated API responses.
- **Extensibility**: Clean Django app separation so each domain (weather, disasters, alerts, etc.) can evolve independently.
- **Accessibility**: Bootstrap 5 responsive grid, ARIA labels, keyboard-navigable tabs, dark/light mode.

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Browser (Client)                         │
│  Bootstrap 5 · Leaflet.js · Chart.js · Vanilla JS / Fetch API  │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS
┌────────────────────────────▼────────────────────────────────────┐
│                    Django Application Server                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ accounts │ │ weather  │ │disasters │ │     alerts       │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │historical│ │favorites │ │ settings │ │  chat_assistant  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
│                    Django REST Framework API                     │
└──────┬──────────────────────────────────────────────────────────┘
       │
┌──────▼──────┐    ┌──────────────────────────────────────────────┐
│ PostgreSQL  │    │           External APIs                       │
│  Database   │    │  OpenWeatherMap · WeatherAPI.com · USGS       │
└─────────────┘    │  NASA FIRMS · GDACS                          │
                   └──────────────────────────────────────────────┘
```

### Django Project Structure

```
weatherguard/                    # Django project root
├── weatherguard/                # Project package
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/                # User auth, UserProfile, settings
│   ├── weather/                 # WeatherService, WeatherCache, current/forecast
│   ├── disasters/               # DisasterService, DisasterEvent
│   ├── alerts/                  # AlertService, AlertNotification
│   ├── historical/              # ClimateService, HistoricalClimate, TravelRecommendation
│   ├── favorites/               # SavedLocation management
│   └── chat_assistant/          # AIAssistant rule-based engine
├── templates/
│   ├── base.html
│   ├── accounts/
│   ├── dashboard/
│   └── partials/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── media/                       # User-uploaded profile photos
├── management/
│   └── commands/
│       └── seed_data.py
├── requirements.txt
├── .env.example
└── README.md
```

### App Responsibilities

| App | Responsibility |
|-----|---------------|
| `accounts` | Registration, login, logout, password reset, UserProfile CRUD, profile photo upload |
| `weather` | WeatherService (fetch + cache), current weather, hourly/daily forecast, map layer tile proxying |
| `disasters` | DisasterService (USGS, NASA FIRMS, GDACS), DisasterEvent storage, risk score computation |
| `alerts` | AlertService, AlertNotification generation, in-app + email + push dispatch |
| `historical` | ClimateService, HistoricalClimate storage, TravelScore computation, TravelRecommendation |
| `favorites` | SavedLocation CRUD, per-location weather summary aggregation |
| `chat_assistant` | Rule-based AIAssistant, intent parsing, response generation using platform APIs |

---

## Components and Interfaces

### Service Layer

Each domain app exposes a service class that encapsulates all business logic and external API calls. Views and API endpoints call service methods rather than directly querying external APIs or the database.

```
WeatherService
  + get_current_weather(city: str | None, lat: float | None, lon: float | None) -> dict
  + get_forecast(city: str, days: int) -> dict
  + get_map_layer_url(layer: str) -> str
  + _fetch_from_api(endpoint: str, params: dict) -> dict
  + _get_or_create_cache(cache_key: str, fetch_fn: callable) -> dict

DisasterService
  + get_active_events(event_type: str | None, start_date: date | None, end_date: date | None) -> QuerySet
  + refresh_earthquake_data() -> int          # returns count of new records
  + refresh_wildfire_data() -> int
  + refresh_gdacs_data() -> int
  + compute_risk_score(lat: float, lon: float, radius_km: float) -> float

AlertService
  + generate_alerts_for_user(user: User, weather_data: dict) -> list[AlertNotification]
  + dispatch_email_alert(alert: AlertNotification) -> None
  + dispatch_push_alert(alert: AlertNotification) -> None
  + mark_as_read(alert_id: int, user: User) -> AlertNotification

ClimateService
  + get_climate_data(city: str) -> list[HistoricalClimate]
  + compute_travel_score(climate: HistoricalClimate) -> int
  + get_travel_recommendation(city: str) -> TravelRecommendation

AIAssistant
  + process_query(query: str, user: User | None, session_history: list) -> str
  + _detect_intent(query: str) -> str
  + _fetch_context_data(intent: str, entities: dict) -> dict
  + _generate_response(intent: str, context: dict) -> str
```

### REST API Endpoints

All endpoints are prefixed with `/api/`. Authentication uses Django session cookies (CSRF-protected). Rate limiting is applied at the view level using `django-ratelimit`.

| Endpoint | Method | Auth Required | Description |
|----------|--------|--------------|-------------|
| `/api/weather/current/` | GET | No | Current weather for city or coordinates |
| `/api/weather/forecast/` | GET | No | Hourly + daily forecast |
| `/api/weather/map-layers/` | GET | No | Available map layer metadata + tile URL templates |
| `/api/disasters/` | GET | No | Filtered list of DisasterEvents |
| `/api/alerts/` | GET, PATCH | Yes | List alerts; mark as read |
| `/api/historical-climate/` | GET | No | Monthly climate stats for a city |
| `/api/travel-recommendation/` | GET | No | TravelScore and recommendations for a city |
| `/api/favorites/` | GET, POST, DELETE | Yes | List, add, remove SavedLocations |
| `/api/settings/` | GET, PUT | Yes | Retrieve and update UserProfile settings |
| `/api/chat-assistant/` | POST | No | Submit a question; receive AI response |

### Frontend Component Map

```
index.html (single-page tabbed layout)
├── Tab: Weather
│   ├── SearchBar component
│   ├── CurrentWeatherCard (glassmorphism)
│   ├── HourlyForecastStrip (Chart.js line)
│   ├── DailyForecastGrid
│   ├── AQI + UVI badges
│   └── ClothingSuggestionCard
├── Tab: Weather Map
│   ├── LeafletMap (full-width)
│   ├── LayerSelector sidebar
│   └── MapLegend
├── Tab: Disaster Map
│   ├── LeafletMap (full-width)
│   ├── DisasterFilterPanel
│   └── RiskScoreBadge
├── Tab: Alert Notifications
│   ├── UnreadBadge
│   ├── AlertFilterBar
│   └── AlertList (paginated)
├── Tab: Historical Climate & Best Time to Visit
│   ├── CitySearchBar
│   ├── ClimateCharts (Chart.js bar + line)
│   ├── TravelScoreGrid (monthly)
│   └── TouristSeasonBadges
├── Tab: Favorites
│   ├── FavoritesList
│   └── AddFavoriteModal
├── Tab: Settings
│   ├── ProfileForm
│   ├── ThemeToggle
│   ├── UnitSelector
│   └── NotificationPreferences
└── Tab: Admin Dashboard (staff only)
    ├── UserManagementTable
    ├── CacheManagementTable
    ├── AlertManagementTable
    ├── APIRequestLog
    └── SystemHealthPanel
```

---

## Data Models

### accounts app

```python
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    temperature_unit = models.CharField(max_length=1, choices=[('C','Celsius'),('F','Fahrenheit')], default='C')
    language = models.CharField(max_length=10, default='en')
    default_city = models.CharField(max_length=100, blank=True)
    dark_mode = models.BooleanField(default=False)
    email_alerts = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'accounts_userprofile'
```

### weather app

```python
class WeatherCache(models.Model):
    cache_key = models.CharField(max_length=255, unique=True, db_index=True)
    # cache_key format: "current:{city_slug}" or "forecast:{city_slug}:{days}"
    data = models.JSONField()
    fetched_at = models.DateTimeField(auto_now=True)
    is_stale = models.BooleanField(default=False)

    class Meta:
        db_table = 'weather_cache'

    @property
    def is_expired(self) -> bool:
        from django.utils import timezone
        return (timezone.now() - self.fetched_at).total_seconds() > 600  # 10 minutes
```

### disasters app

```python
class DisasterEvent(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'), ('medium', 'Medium'),
        ('high', 'High'), ('critical', 'Critical'),
    ]
    TYPE_CHOICES = [
        ('earthquake','Earthquake'), ('flood','Flood'), ('cyclone','Cyclone'),
        ('hurricane','Hurricane'), ('wildfire','Wildfire'), ('landslide','Landslide'),
        ('tsunami','Tsunami'), ('volcanic','Volcanic Eruption'), ('drought','Drought'),
    ]
    external_id = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=500)
    event_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    description = models.TextField(blank=True)
    source = models.CharField(max_length=50)   # 'usgs', 'nasa_firms', 'gdacs'
    source_url = models.URLField(blank=True)
    event_date = models.DateTimeField()
    fetched_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'disasters_event'
        indexes = [
            models.Index(fields=['event_type', 'severity']),
            models.Index(fields=['event_date']),
            models.Index(fields=['latitude', 'longitude']),
        ]
```

### alerts app

```python
class AlertNotification(models.Model):
    SEVERITY_CHOICES = [
        ('low','Low'), ('medium','Medium'), ('high','High'), ('critical','Critical'),
    ]
    ALERT_TYPE_CHOICES = [
        ('heavy_rain','Heavy Rain'), ('flood','Flood'), ('earthquake','Earthquake'),
        ('tsunami','Tsunami'), ('extreme_heat','Extreme Heat'), ('poor_aqi','Poor Air Quality'),
        ('wildfire','Wildfire'), ('storm','Storm'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=50, choices=ALERT_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    city = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    push_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alerts_notification'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'is_read', '-created_at'])]
```

### historical app

```python
class HistoricalClimate(models.Model):
    city = models.CharField(max_length=100, db_index=True)
    country_code = models.CharField(max_length=5)
    month = models.IntegerField()  # 1–12
    avg_temp_c = models.FloatField()
    min_temp_c = models.FloatField()
    max_temp_c = models.FloatField()
    avg_rainfall_mm = models.FloatField()
    avg_humidity_pct = models.FloatField()
    avg_sunshine_hours = models.FloatField()
    data_source = models.CharField(max_length=100, default='seeded')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'historical_climate'
        unique_together = [('city', 'month')]

class TravelRecommendation(models.Model):
    city = models.CharField(max_length=100, db_index=True)
    country_code = models.CharField(max_length=5)
    month = models.IntegerField()  # 1–12
    travel_score = models.IntegerField()  # 0–100
    season_label = models.CharField(max_length=20)  # 'peak', 'shoulder', 'off-peak'
    beach_suitability = models.CharField(max_length=20)
    hiking_suitability = models.CharField(max_length=20)
    sightseeing_suitability = models.CharField(max_length=20)
    summary = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'historical_travel_recommendation'
        unique_together = [('city', 'month')]
```

### favorites app

```python
class SavedLocation(models.Model):
    CATEGORY_CHOICES = [
        ('favorite_city', 'Favorite City'),
        ('tourist_destination', 'Favorite Tourist Destination'),
        ('disaster_watch', 'Disaster Watch Region'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_locations')
    city = models.CharField(max_length=100)
    country_code = models.CharField(max_length=5)
    latitude = models.FloatField()
    longitude = models.FloatField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='favorite_city')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'favorites_savedlocation'
        unique_together = [('user', 'city', 'country_code')]
        constraints = [
            models.CheckConstraint(
                check=models.Q(user__saved_locations__count__lte=50),
                name='max_50_saved_locations'
            )
        ]
```

### Database Entity-Relationship Diagram

```
User (Django built-in)
 ├── UserProfile (1:1)
 ├── SavedLocation (1:N)
 └── AlertNotification (1:N)

WeatherCache (standalone, keyed by cache_key string)

DisasterEvent (standalone, keyed by external_id)

HistoricalClimate (standalone, keyed by city+month)
TravelRecommendation (standalone, keyed by city+month)
```

---

## External API Integration Services

### OpenWeatherMap Integration

Used for: current weather, hourly/daily forecast, map tile layers.

```
Base URL: https://api.openweathermap.org/data/2.5/
Tile URL: https://tile.openweathermap.org/map/{layer}/{z}/{x}/{y}.png?appid={key}

Endpoints used:
  GET /weather?q={city}&appid={key}&units=metric
  GET /forecast?q={city}&cnt=40&appid={key}&units=metric
  GET /air_pollution?lat={lat}&lon={lon}&appid={key}
  GET /uvi?lat={lat}&lon={lon}&appid={key}

Map layers: precipitation_new, temp_new, wind_new, clouds_new, pressure_new, snow, lightning
```

### WeatherAPI.com Integration

Used for: 14-day extended forecast, UV index, AQI (fallback/supplement).

```
Base URL: https://api.weatherapi.com/v1/
  GET /forecast.json?key={key}&q={city}&days=14&aqi=yes&alerts=yes
```

### USGS Earthquake API

Used for: real-time earthquake events.

```
Base URL: https://earthquake.usgs.gov/fdsnws/event/1/
  GET /query?format=geojson&starttime={date}&minmagnitude=2.5&limit=500
```

### NASA FIRMS API

Used for: active wildfire hotspots.

```
Base URL: https://firms.modaps.eosdis.nasa.gov/api/
  GET /area/csv/{key}/VIIRS_SNPP_NRT/{bbox}/{days}
```

### GDACS API

Used for: floods, cyclones, hurricanes, tsunamis, volcanic eruptions.

```
Base URL: https://www.gdacs.org/gdacsapi/api/
  GET /events/geteventlist/SEARCH?eventtype={type}&alertlevel={level}&fromDate={date}
```

### API Integration Architecture

```
┌─────────────────────────────────────────────────────┐
│              ExternalAPIClient (base class)          │
│  + get(url, params, timeout=10) -> dict              │
│  + _handle_error(response) -> None                   │
│  + _log_request(url, status, latency) -> None        │
└──────────────────────┬──────────────────────────────┘
                       │ inherits
    ┌──────────────────┼──────────────────┐
    ▼                  ▼                  ▼
OpenWeatherClient  USGSClient        GDACSClient
WeatherAPIClient   NASAFIRMSClient
```

All clients log each request to an `APIRequestLog` table (endpoint, timestamp, status, latency) for the Admin Dashboard.

---

## Frontend Architecture

### Template Structure

```
templates/
├── base.html                  # Bootstrap 5 shell, dark/light mode toggle, nav tabs
├── dashboard/
│   └── index.html             # Main single-page tabbed dashboard
├── accounts/
│   ├── login.html
│   ├── register.html
│   ├── password_reset.html
│   └── profile.html
└── partials/
    ├── _weather_card.html
    ├── _forecast_strip.html
    ├── _alert_item.html
    ├── _favorite_item.html
    └── _admin_health.html
```

### Static Files Structure

```
static/
├── css/
│   ├── main.css               # Custom styles, glassmorphism, gradients
│   ├── dark-mode.css          # Dark theme overrides
│   └── animations.css         # Weather background animations (keyframes)
├── js/
│   ├── app.js                 # Tab routing, global state, fetch wrappers
│   ├── weather.js             # Current weather + forecast rendering
│   ├── weather-map.js         # Leaflet weather map, layer switching
│   ├── disaster-map.js        # Leaflet disaster map, marker clustering
│   ├── alerts.js              # Alert list, badge update, toast notifications
│   ├── historical.js          # Chart.js climate charts, travel score grid
│   ├── favorites.js           # Favorites CRUD, weather summary cards
│   ├── settings.js            # Settings form, theme toggle, unit switching
│   ├── chat-assistant.js      # Chat UI, session history, streaming response
│   └── admin.js               # Admin dashboard tables, health polling
└── images/
    ├── weather-icons/          # Animated SVG weather icons
    └── backgrounds/            # Fallback background images
```

### Dark/Light Mode Implementation

Theme state is stored in `localStorage` and in `UserProfile.dark_mode`. On page load, the JS reads `localStorage` first (for instant application before the DOM renders) and then syncs with the server setting.

```javascript
// Instant theme application (in <head>, before body renders)
const theme = localStorage.getItem('theme') || 'light';
document.documentElement.setAttribute('data-theme', theme);
```

CSS uses `[data-theme="dark"]` attribute selectors so no class toggling is needed:

```css
[data-theme="dark"] { --bg-primary: #0d1117; --text-primary: #e6edf3; }
[data-theme="light"] { --bg-primary: #f0f4f8; --text-primary: #1a202c; }
```

### Glassmorphism Card Style

```css
.glass-card {
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.18);
}
```

### Weather Background Animations

Each weather condition maps to a CSS animation class applied to `<body>`:

| Condition | Class | Animation |
|-----------|-------|-----------|
| Clear / Sunny | `.bg-sunny` | Slow radial gradient pulse |
| Rain | `.bg-rainy` | Falling rain particle keyframes |
| Snow | `.bg-snowy` | Falling snowflake keyframes |
| Thunderstorm | `.bg-storm` | Lightning flash + dark overlay |
| Night | `.bg-night` | Star-field parallax |
| Clouds | `.bg-cloudy` | Drifting cloud shapes |

### Leaflet.js Map Configuration

Both the Weather Map and Disaster Map use Leaflet.js with the following shared configuration:

```javascript
const map = L.map('map-container', {
  center: [userLat, userLon],
  zoom: 6,
  zoomControl: true,
  fullscreenControl: true,   // leaflet.fullscreen plugin
});

// Base tile layer
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© OpenStreetMap contributors',
  maxZoom: 18,
}).addTo(map);
```

Disaster markers use `L.MarkerClusterGroup` (Leaflet.markercluster plugin) to avoid overcrowding at low zoom levels. Severity colors are applied via custom `L.divIcon` with inline SVG.

### Chart.js Configuration

Historical climate charts use two chart types:

- **Temperature line chart**: monthly avg/min/max temperature with gradient fill
- **Rainfall bar chart**: monthly average rainfall in mm
- **Travel score radar chart**: per-month score across temperature, rainfall, sunshine dimensions

All charts respect the active theme (dark/light) by reading CSS variables at render time.

---

## Authentication and Security Design

### Authentication Flow

```
Registration:
  POST /accounts/register/ → validate form → create User → create UserProfile (signal) → login → redirect dashboard

Login:
  POST /accounts/login/ → authenticate → set session cookie → redirect

Password Reset:
  POST /accounts/password-reset/ → generate token (24h TTL) → send email → user clicks link → POST new password
```

### CSRF Protection

All state-changing requests (POST, PUT, PATCH, DELETE) require the Django CSRF token. The frontend reads the token from the `csrftoken` cookie and includes it in the `X-CSRFToken` header for all Fetch API calls:

```javascript
const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
fetch('/api/favorites/', {
  method: 'POST',
  headers: { 'X-CSRFToken': csrfToken, 'Content-Type': 'application/json' },
  body: JSON.stringify(payload),
});
```

### Rate Limiting

Applied using `django-ratelimit` at the view level:

```python
@ratelimit(key='ip', rate='60/m', method='ALL', block=True)
class WeatherCurrentView(APIView): ...
```

Write endpoints on `/api/favorites/`, `/api/alerts/`, and `/api/settings/` additionally require `IsAuthenticated` permission.

### Input Validation

All API views use DRF serializers with explicit field validation:

- City names: `max_length=100`, regex `^[a-zA-Z\s\-,\.]+$`
- Coordinates: `FloatField` with `min_value`/`max_value` validators
- Chat queries: `max_length=500`, HTML-stripped via `bleach`
- File uploads (profile photo): MIME type check (`image/jpeg`, `image/png`, `image/webp`), max 5 MB

### Environment Variables

All secrets are loaded via `python-decouple` from a `.env` file:

```
SECRET_KEY=
DEBUG=False
DATABASE_URL=
OPENWEATHERMAP_API_KEY=
WEATHERAPI_KEY=
NASA_FIRMS_API_KEY=
GDACS_API_KEY=
EMAIL_HOST=
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
ALLOWED_HOSTS=
CORS_ALLOWED_ORIGINS=
```

### CORS Configuration

`django-cors-headers` is configured to allow only the origins listed in `CORS_ALLOWED_ORIGINS`. In production this is the platform's own domain. In development it includes `http://localhost:8000`.

---

## AI Assistant Design

The AIAssistant is a rule-based engine that does not call any external LLM API. It uses intent detection, entity extraction, and data fetching from the platform's own APIs to generate structured natural-language responses.

### Intent Categories

| Intent | Trigger Keywords | Data Source |
|--------|-----------------|-------------|
| `current_weather` | "weather", "temperature", "how hot", "how cold" | `/api/weather/current/` |
| `rain_probability` | "rain", "umbrella", "precipitation" | `/api/weather/forecast/` |
| `clothing_advice` | "wear", "clothes", "outfit", "dress" | `/api/weather/current/` |
| `travel_safety` | "safe to travel", "disaster", "risk" | `/api/disasters/` |
| `best_time_to_visit` | "best time", "when to visit", "good month" | `/api/travel-recommendation/` |
| `aqi_info` | "air quality", "pollution", "AQI" | `/api/weather/current/` |
| `unknown` | (fallback) | — |

### Response Generation Pipeline

```
User Query
    │
    ▼
Intent Detection (keyword matching + simple regex)
    │
    ▼
Entity Extraction (city name, month, activity type)
    │
    ▼
Data Fetch (internal API call with service layer)
    │
    ▼
Template-Based Response Assembly
    │
    ▼
Response String → JSON → Frontend chat bubble
```

### Session History

The conversation history is stored in the Django session (server-side) as a list of `{role, content}` dicts, capped at the last 20 exchanges. The frontend renders the history on tab load and appends new exchanges without a page reload.

### Fallback Behavior

If intent is `unknown` or the required city entity cannot be extracted, the assistant responds:

> "I couldn't find enough information to answer that. Could you specify a city name and what you'd like to know — for example, 'What's the weather in Paris?' or 'Is it a good time to visit Tokyo?'"

---

## Caching Strategy

### WeatherCache Model

The `WeatherCache` model stores serialized JSON responses keyed by a deterministic string:

| Cache Key Pattern | TTL | Invalidation |
|-------------------|-----|-------------|
| `current:{city_slug}` | 10 min | Auto-expire on next read; manual via Admin |
| `forecast:{city_slug}:{days}` | 10 min | Auto-expire on next read |
| `current:coord:{lat_2dp}:{lon_2dp}` | 10 min | Auto-expire on next read |

### Cache Read/Write Flow

```
Request arrives for city weather
    │
    ▼
Look up WeatherCache by cache_key
    │
    ├── Found AND not expired → return cached data
    │
    ├── Found AND expired → fetch from API → update cache → return fresh data
    │
    └── Not found → fetch from API → create cache record → return fresh data

If API fetch fails:
    └── Return most recent cache record (any age) + set is_stale=True in response
```

### Disaster Data Refresh

`DisasterService.refresh_*()` methods are called by a Django management command scheduled via cron (or Celery Beat in production) every 30 minutes. New records are inserted; existing records matched by `external_id` are updated.

---

## Admin Dashboard Design

The Admin Dashboard is a Django template-rendered page (not a separate SPA) accessible only to `is_staff=True` users. It uses the same Bootstrap 5 + glassmorphism styling as the main dashboard.

### Panels

1. **User Management**: Paginated table of all Users with activate/deactivate/delete actions. Deletion triggers Django's cascade delete for UserProfile, SavedLocation, and AlertNotification.

2. **Cache Management**: Table of WeatherCache records showing cache_key, fetched_at, is_stale, and a "Refresh" button that calls `WeatherService.get_current_weather()` with `force_refresh=True`.

3. **Alert Management**: Table of all AlertNotification records with create/edit/delete actions via Django forms.

4. **API Request Log**: Last 1000 entries from the `APIRequestLog` model, showing endpoint, timestamp, HTTP status, and latency in ms. Auto-refreshes every 60 seconds via polling.

5. **System Health**: Polling panel (every 30 seconds) that checks:
   - Database: `django.db.connection.ensure_connection()`
   - OpenWeatherMap: lightweight ping to `/weather?q=London`
   - Cache hit rate: `WeatherCache` hits vs. misses in the last hour
   - Active users: `User.objects.filter(last_login__gte=now()-timedelta(hours=24)).count()`

### APIRequestLog Model

```python
class APIRequestLog(models.Model):
    endpoint = models.CharField(max_length=255)
    method = models.CharField(max_length=10)
    status_code = models.IntegerField()
    latency_ms = models.IntegerField()
    ip_address = models.GenericIPAddressField(null=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_api_request_log'
        ordering = ['-timestamp']
        indexes = [models.Index(fields=['-timestamp'])]
```

Logging is implemented as a DRF middleware class that wraps each request/response cycle.

---

