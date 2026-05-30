# Implementation Plan: WeatherGuard – Smart Weather and Disaster Intelligence Platform

## Overview

Implement the WeatherGuard platform incrementally, starting with project scaffolding and the database layer, then building each Django app (accounts, weather, disasters, alerts, historical, favorites, chat_assistant), followed by the REST API, frontend, and finally admin dashboard and configuration deliverables. Each task builds directly on the previous ones so no code is left orphaned.

## Tasks

- [ ] 1. Project scaffolding and configuration
  - [x] 1.1 Restructure Django project settings into base/development/production split
    - Create `weatherguard/settings/base.py`, `development.py`, `production.py`
    - Move existing `weatherguard/settings.py` content into `base.py`; add environment-specific overrides
    - Configure `python-decouple` to load all secrets from `.env`
    - Add `DATABASE_URL`, `SECRET_KEY`, `DEBUG`, all external API keys, email, CORS, and `ALLOWED_HOSTS` to `base.py` via decouple
    - _Requirements: 11.4, 13.5_
  - [x] 1.2 Create `apps/` directory and register all Django apps
    - Create `apps/accounts`, `apps/weather`, `apps/disasters`, `apps/alerts`, `apps/historical`, `apps/favorites`, `apps/chat_assistant` with `apps.py`, `models.py`, `views.py`, `urls.py`, `serializers.py`, `services.py`, `admin.py`, `tests.py`
    - Register all apps in `INSTALLED_APPS`
    - Configure `MEDIA_ROOT`, `STATIC_ROOT`, `TEMPLATES`, `AUTH_USER_MODEL`
    - _Requirements: 13.2_
  - [x] 1.3 Install and configure third-party packages
    - Add `djangorestframework`, `django-cors-headers`, `django-ratelimit`, `django-environ`/`python-decouple`, `Pillow`, `bleach`, `psycopg2-binary` to `requirements.txt` with pinned versions
    - Configure `corsheaders` middleware and `REST_FRAMEWORK` defaults in `base.py`
    - _Requirements: 11.3, 11.7, 13.2_
  - [x] 1.4 Create `.env.example` and `README.md`
    - List all required environment variables in `.env.example` without values
    - Write `README.md` covering: env config, migrations, static collection, seed data, dev server startup
    - _Requirements: 13.3, 13.4_

- [x] 2. Database models
  - [x] 2.1 Implement `accounts` app models and signals
    - Write `UserProfile` model with all fields as specified in the design
    - Create a `post_save` signal on `User` to auto-create `UserProfile`
    - Register `UserProfile` in `accounts/admin.py`
    - Generate and apply migration
    - _Requirements: 2.1, 2.2_
  - [x] 2.2 Implement `weather` app models
    - Write `WeatherCache` model with `cache_key`, `data` (JSONField), `fetched_at`, `is_stale`
    - Add `is_expired` property (10-minute TTL)
    - Generate and apply migration
    - _Requirements: 3.9_
  - [x] 2.3 Implement `disasters` app models
    - Write `DisasterEvent` model with all fields, choices, and composite indexes
    - Register in `disasters/admin.py`
    - Generate and apply migration
    - _Requirements: 5.1, 5.2, 5.3, 5.9_
  - [x] 2.4 Implement `alerts` app models
    - Write `AlertNotification` model with all fields, choices, ordering, and composite index
    - Register in `alerts/admin.py`
    - Generate and apply migration
    - _Requirements: 6.1, 6.2_
  - [x] 2.5 Implement `historical` app models
    - Write `HistoricalClimate` and `TravelRecommendation` models with `unique_together` constraints
    - Register both in `historical/admin.py`
    - Generate and apply migration
    - _Requirements: 7.1, 7.3_
  - [x] 2.6 Implement `favorites` app models
    - Write `SavedLocation` model with `CATEGORY_CHOICES`, `unique_together`, and 50-location constraint
    - Register in `favorites/admin.py`
    - Generate and apply migration
    - _Requirements: 8.1, 8.5_
  - [x] 2.7 Implement `APIRequestLog` model in a shared `core` module or `weather` app
    - Write `APIRequestLog` with `endpoint`, `method`, `status_code`, `latency_ms`, `ip_address`, `user`, `timestamp`
    - Add index on `-timestamp`
    - Generate and apply migration
    - _Requirements: 10.5_
  - [ ]* 2.8 Write unit tests for model constraints and properties
    - Test `WeatherCache.is_expired` property at boundary (exactly 600 s, 599 s, 601 s)
    - Test `SavedLocation` unique_together constraint raises `IntegrityError` on duplicate
    - Test `UserProfile` auto-creation signal fires on `User` save
    - _Requirements: 2.1, 3.9, 8.5_

- [x] 3. Checkpoint – Ensure all migrations apply cleanly and model tests pass
  - Run `python manage.py migrate` and confirm zero errors
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 4. External API client layer
  - [x] 4.1 Implement `ExternalAPIClient` base class
    - Write `get(url, params, timeout=10)` method with error handling and `_log_request` that writes to `APIRequestLog`
    - Raise a custom `ExternalAPIError` on non-2xx responses
    - _Requirements: 11.4, 10.5_
  - [~] 4.2 Implement `OpenWeatherClient` and `WeatherAPIClient`
    - Subclass `ExternalAPIClient`; implement methods for `/weather`, `/forecast`, `/air_pollution`, `/uvi`, and WeatherAPI `/forecast.json`
    - Load API keys from settings (decouple)
    - _Requirements: 3.1, 3.3, 3.5, 3.6, 3.7_
  - [~] 4.3 Implement `USGSClient`, `NASAFIRMSClient`, and `GDACSClient`
    - Subclass `ExternalAPIClient`; implement query methods for each disaster data source
    - _Requirements: 5.1, 5.2, 5.3_
  - [ ]* 4.4 Write unit tests for API clients using mocked HTTP responses
    - Mock `requests.get` to return fixture JSON; assert correct parsing and `APIRequestLog` entry creation
    - Test `ExternalAPIError` is raised on 4xx/5xx responses
    - _Requirements: 11.4_

- [ ] 5. WeatherService and caching
  - [~] 5.1 Implement `WeatherService` with cache read/write logic
    - Write `get_current_weather(city, lat, lon)` and `get_forecast(city, days)` using `_get_or_create_cache`
    - Implement cache key generation (`current:{city_slug}`, `forecast:{city_slug}:{days}`, `current:coord:{lat}:{lon}`)
    - On API failure, return most recent `WeatherCache` record and set `is_stale=True` in response dict
    - Implement `force_refresh` parameter for admin cache invalidation
    - _Requirements: 3.1, 3.9, 3.10_
  - [~] 5.2 Implement `get_map_layer_url` in `WeatherService`
    - Return tile URL template for each supported layer (precipitation_new, temp_new, wind_new, clouds_new, pressure_new, snow, lightning)
    - _Requirements: 4.2_
  - [ ]* 5.3 Write unit tests for `WeatherService` caching behaviour
    - Test cache hit path (no API call made when cache is fresh)
    - Test cache miss path (API called, cache record created)
    - Test stale fallback path (API fails, stale data returned with `is_stale=True`)
    - _Requirements: 3.9, 3.10_

- [ ] 6. DisasterService and AlertService
  - [~] 6.1 Implement `DisasterService`
    - Write `refresh_earthquake_data()`, `refresh_wildfire_data()`, `refresh_gdacs_data()` using the API clients; upsert `DisasterEvent` records by `external_id`
    - Write `get_active_events(event_type, start_date, end_date)` returning a filtered `QuerySet`
    - Write `compute_risk_score(lat, lon, radius_km)` based on density and severity of nearby events
    - On API failure, log the error and return existing `DisasterEvent` records
    - _Requirements: 5.1, 5.2, 5.3, 5.8, 5.9, 5.10_
  - [~] 6.2 Implement `AlertService`
    - Write `generate_alerts_for_user(user, weather_data)` that creates `AlertNotification` records for each triggering condition
    - Write `dispatch_email_alert(alert)` using Django's email backend
    - Write `dispatch_push_alert(alert)` stub (Web Push or no-op if push not configured)
    - Write `mark_as_read(alert_id, user)` that sets `is_read=True`
    - _Requirements: 6.1, 6.2, 6.4, 6.5, 6.7_
  - [ ]* 6.3 Write unit tests for `DisasterService` and `AlertService`
    - Test `get_active_events` filtering by type and date range
    - Test `compute_risk_score` returns 0.0 when no events within radius
    - Test `generate_alerts_for_user` creates correct alert types for given weather conditions
    - Test `mark_as_read` raises `PermissionDenied` for wrong user
    - _Requirements: 5.6, 5.7, 5.8, 6.1, 6.7_

- [ ] 7. ClimateService and AIAssistant
  - [~] 7.1 Implement `ClimateService`
    - Write `get_climate_data(city)` returning all 12 `HistoricalClimate` records for the city
    - Write `compute_travel_score(climate)` using temperature comfort, rainfall, and sunshine hours formula (0–100)
    - Write `get_travel_recommendation(city)` returning or creating `TravelRecommendation` records
    - _Requirements: 7.1, 7.3, 7.4, 7.5, 7.6_
  - [~] 7.2 Implement `AIAssistant` rule-based engine
    - Write `_detect_intent(query)` using keyword matching and simple regex for all six intent categories
    - Write `_fetch_context_data(intent, entities)` calling the appropriate service method
    - Write `_generate_response(intent, context)` using template strings for each intent
    - Write `process_query(query, user, session_history)` orchestrating the pipeline
    - Implement fallback response for `unknown` intent or missing city entity
    - Store and retrieve session history from Django session (capped at 20 exchanges)
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_
  - [ ]* 7.3 Write unit tests for `ClimateService` and `AIAssistant`
    - Test `compute_travel_score` returns value in [0, 100] for boundary climate inputs
    - Test `_detect_intent` correctly classifies each intent keyword
    - Test `process_query` returns fallback message when city entity is absent
    - _Requirements: 7.3, 9.2, 9.6_

- [~] 8. Checkpoint – Ensure all service-layer tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. DRF serializers and REST API endpoints
  - [~] 9.1 Write DRF serializers for all models
    - `UserProfileSerializer`, `WeatherCacheSerializer`, `DisasterEventSerializer`, `AlertNotificationSerializer`, `HistoricalClimateSerializer`, `TravelRecommendationSerializer`, `SavedLocationSerializer`
    - Add field-level validators: city name regex, coordinate range, chat query `max_length=500` + bleach sanitization, profile photo MIME + size check
    - _Requirements: 11.5_
  - [~] 9.2 Implement weather API views
    - `WeatherCurrentView` (GET `/api/weather/current/`) — calls `WeatherService.get_current_weather`; apply `@ratelimit(rate='60/m')`
    - `WeatherForecastView` (GET `/api/weather/forecast/`) — calls `WeatherService.get_forecast`
    - `WeatherMapLayersView` (GET `/api/weather/map-layers/`) — returns layer metadata and tile URL templates
    - Return structured JSON error on 4xx/5xx
    - _Requirements: 3.1, 3.2, 3.5, 3.6, 3.7, 4.2, 11.1, 11.3, 11.6_
  - [~] 9.3 Implement disaster and alert API views
    - `DisasterListView` (GET `/api/disasters/`) — calls `DisasterService.get_active_events` with query param filters
    - `AlertListView` (GET `/api/alerts/`) — `IsAuthenticated`; returns paginated alerts for request user
    - `AlertMarkReadView` (PATCH `/api/alerts/{id}/`) — `IsAuthenticated`; calls `AlertService.mark_as_read`
    - _Requirements: 5.4, 5.6, 5.7, 6.6, 6.7, 6.8, 11.1, 11.2_
  - [~] 9.4 Implement historical, favorites, settings, and chat API views
    - `HistoricalClimateView` (GET `/api/historical-climate/`) — calls `ClimateService.get_climate_data`
    - `TravelRecommendationView` (GET `/api/travel-recommendation/`) — calls `ClimateService.get_travel_recommendation`
    - `FavoritesView` (GET, POST, DELETE `/api/favorites/`) — `IsAuthenticated`; CRUD on `SavedLocation`
    - `SettingsView` (GET, PUT `/api/settings/`) — `IsAuthenticated`; read/update `UserProfile`
    - `ChatAssistantView` (POST `/api/chat-assistant/`) — calls `AIAssistant.process_query`
    - _Requirements: 7.1, 7.3, 8.1, 8.3, 8.5, 8.6, 9.1, 9.3, 11.1, 11.2_
  - [~] 9.5 Wire all API views into `weatherguard/urls.py` under `/api/` prefix
    - Include each app's `urls.py`; confirm all ten endpoint paths match the design spec
    - _Requirements: 11.1_
  - [ ]* 9.6 Write integration tests for REST API endpoints
    - Use DRF `APIClient` to test auth-required endpoints return 401 for anonymous users
    - Test rate-limit header is present on weather endpoints
    - Test `FavoritesView` POST enforces 50-location limit
    - Test `ChatAssistantView` strips HTML from query via bleach
    - _Requirements: 11.2, 11.3, 11.5, 8.5_

- [ ] 10. Authentication views and account management
  - [~] 10.1 Implement registration, login, logout, and password-reset views
    - Write `RegisterView`, `LoginView`, `LogoutView` using Django's auth framework
    - Write `PasswordResetView` and `PasswordResetConfirmView` with 24-hour token expiry
    - Apply CSRF protection to all form submissions
    - Hash passwords using Django's default PBKDF2 algorithm (no custom override needed)
    - Redirect to dashboard after login; redirect to login after logout
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9_
  - [~] 10.2 Implement profile photo upload in `SettingsView`
    - Validate MIME type (`image/jpeg`, `image/png`, `image/webp`) and max 5 MB in serializer
    - Save to `media/profile_photos/`
    - _Requirements: 2.8_
  - [ ]* 10.3 Write unit tests for authentication flows
    - Test duplicate email/username registration returns 400 with descriptive error
    - Test login with invalid credentials returns error and does not set session
    - Test password-reset token expires after 24 hours
    - _Requirements: 1.3, 1.5, 1.7_

- [ ] 11. Base templates and static file structure
  - [~] 11.1 Create `templates/base.html` with Bootstrap 5 shell
    - Include Bootstrap 5 CSS/JS, Leaflet.js, Chart.js CDN links
    - Add dark/light mode `data-theme` attribute on `<html>`; inject theme-init script in `<head>` reading `localStorage`
    - Add tab navigation bar with eight tabs (Weather, Weather Map, Disaster Map, Alert Notifications, Historical Climate & Best Time to Visit, Favorites, Settings, Admin Dashboard)
    - Add unread alert badge on Alert Notifications tab
    - Add collapsible nav for mobile (Bootstrap navbar-toggler)
    - _Requirements: 12.2, 12.5, 12.8, 6.9_
  - [~] 11.2 Create CSS files: `main.css`, `dark-mode.css`, `animations.css`
    - Define CSS custom properties for light and dark themes using `[data-theme]` selectors
    - Implement `.glass-card` glassmorphism style
    - Implement weather background animation classes: `.bg-sunny`, `.bg-rainy`, `.bg-snowy`, `.bg-storm`, `.bg-night`, `.bg-cloudy`
    - _Requirements: 12.3, 12.4, 12.5, 12.7_
  - [~] 11.3 Create account templates: `login.html`, `register.html`, `password_reset.html`, `profile.html`
    - Extend `base.html`; use Bootstrap 5 form components
    - _Requirements: 1.1, 2.8_
  - [~] 11.4 Create partial templates: `_weather_card.html`, `_forecast_strip.html`, `_alert_item.html`, `_favorite_item.html`, `_admin_health.html`
    - Each partial uses glassmorphism card style and ARIA labels
    - _Requirements: 12.3, 12.6_

- [ ] 12. Main dashboard template and core JavaScript
  - [~] 12.1 Create `templates/dashboard/index.html`
    - Extend `base.html`; scaffold all eight tab panes with correct IDs
    - Include search bar, current weather card placeholder, hourly forecast strip, daily forecast grid, AQI/UVI badges, clothing suggestion card in Weather tab
    - Include map containers for Weather Map and Disaster Map tabs
    - Include alert list, historical climate charts, favorites list, settings form, and admin panel placeholders
    - _Requirements: 12.2, 3.2, 3.3, 3.5, 3.6, 3.8_
  - [~] 12.2 Implement `static/js/app.js`
    - Tab routing with `history.pushState` for deep-linking
    - Global CSRF token helper for all Fetch API calls
    - Geolocation detection on first load; fall back to `UserProfile.default_city`
    - Weather background animation switcher (maps condition string to CSS class on `<body>`)
    - _Requirements: 2.9, 3.12, 12.4_
  - [~] 12.3 Implement `static/js/weather.js`
    - Fetch `/api/weather/current/` and render temperature, feels-like, condition, humidity, wind, pressure, visibility, AQI, UVI, sunrise/sunset into `_weather_card.html` partial
    - Render hourly forecast strip using Chart.js line chart
    - Render 7-day (and 14-day if available) daily forecast grid
    - Render clothing suggestions and outdoor activity recommendations
    - Apply animated weather icons matching condition
    - Show staleness warning banner when `is_stale=True` in response
    - _Requirements: 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.10, 3.11_

- [ ] 13. Map JavaScript modules
  - [~] 13.1 Implement `static/js/weather-map.js`
    - Initialize Leaflet map centered on user location; add OSM base tile layer
    - Implement layer selector sidebar; on selection, add/remove OWM tile layer within 2 seconds
    - Add map legend panel that updates color scale for active layer
    - Add full-screen toggle using leaflet.fullscreen plugin
    - Add user location marker when geolocation available
    - Add click handler to show weather popup for clicked coordinate (calls `/api/weather/current/` with lat/lon)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8_
  - [~] 13.2 Implement `static/js/disaster-map.js`
    - Initialize Leaflet map; add `L.MarkerClusterGroup`
    - Fetch `/api/disasters/` and render markers with severity color coding (green/yellow/orange/red) using `L.divIcon`
    - Implement disaster type filter checkboxes and date-range filter; re-fetch on change
    - Add click handler to show popup with event title, type, severity, date, description, source link
    - Display risk score badge for current map viewport
    - _Requirements: 5.4, 5.5, 5.6, 5.7, 5.8_

- [ ] 14. Alerts, historical, favorites, settings, and chat JavaScript modules
  - [~] 14.1 Implement `static/js/alerts.js`
    - Fetch `/api/alerts/` and render paginated alert list using `_alert_item.html` partial structure
    - Update unread badge count on tab and in nav
    - Show toast notification when new alert arrives (poll every 60 s)
    - Implement filter bar for alert type and severity
    - On mark-as-read click, call PATCH `/api/alerts/{id}/` and update UI
    - _Requirements: 6.3, 6.6, 6.7, 6.8, 6.9_
  - [~] 14.2 Implement `static/js/historical.js`
    - Fetch `/api/historical-climate/` and render temperature line chart and rainfall bar chart using Chart.js
    - Fetch `/api/travel-recommendation/` and render monthly travel score grid and tourist season badges
    - Read CSS variables at render time to apply correct chart colors for active theme
    - Show descriptive message when no data available for searched city
    - _Requirements: 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8_
  - [~] 14.3 Implement `static/js/favorites.js`
    - Fetch `/api/favorites/` and render list with current weather summary per location
    - Implement "Add Favorite" modal with city, country code, category fields; POST to `/api/favorites/`
    - Implement remove button; DELETE to `/api/favorites/{id}/` and update list
    - On location click, switch to Weather tab and load weather for that city
    - Show duplicate-location error message from API response
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6_
  - [~] 14.4 Implement `static/js/settings.js`
    - Fetch `/api/settings/` and populate settings form (temperature unit, language, default city, dark mode, notification prefs, profile photo)
    - On form submit, PUT to `/api/settings/` and apply changes immediately (theme, unit conversion)
    - Implement theme toggle that writes to `localStorage` and `data-theme` attribute without page reload
    - _Requirements: 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_
  - [~] 14.5 Implement `static/js/chat-assistant.js`
    - Render session history on tab load from server-side session
    - On submit, POST to `/api/chat-assistant/` and append user + assistant bubbles to chat UI
    - Show loading spinner while awaiting response
    - _Requirements: 9.1, 9.3, 9.5_

- [ ] 15. Admin dashboard
  - [~] 15.1 Implement admin dashboard Django view and template
    - Write `AdminDashboardView` restricted to `is_staff=True` (redirect to login otherwise)
    - Create `templates/dashboard/admin.html` extending `base.html` with five panel sections
    - _Requirements: 10.1_
  - [~] 15.2 Implement User Management panel
    - Render paginated `User` table with activate/deactivate toggle and delete button
    - Delete action triggers cascade delete of `UserProfile`, `SavedLocation`, `AlertNotification`
    - _Requirements: 10.2, 10.7_
  - [~] 15.3 Implement Cache Management panel
    - Render `WeatherCache` table with `cache_key`, `fetched_at`, `is_stale` columns
    - "Refresh" button calls `WeatherService.get_current_weather(force_refresh=True)` for that cache key
    - _Requirements: 10.3_
  - [~] 15.4 Implement Alert Management panel
    - Render all `AlertNotification` records with create/edit/delete actions via Django forms
    - _Requirements: 10.4_
  - [~] 15.5 Implement API Request Log panel
    - Render last 1000 `APIRequestLog` entries; auto-refresh every 60 seconds via `setInterval` fetch
    - _Requirements: 10.5_
  - [~] 15.6 Implement System Health panel and `static/js/admin.js`
    - Write `/api/admin/health/` endpoint that checks DB connection, OWM ping, cache hit rate, active users
    - Poll every 30 seconds from `admin.js` and update health indicators
    - _Requirements: 10.6_

- [ ] 16. Seed data management command
  - [~] 16.1 Write `management/commands/seed_data.py`
    - Create sample `DisasterEvent` records covering all event types and severity levels
    - Create `HistoricalClimate` records for at least 5 cities (12 months each)
    - Create `TravelRecommendation` records derived from the seeded climate data
    - Create sample `AlertNotification` records for a demo user
    - Print progress and final counts to stdout
    - _Requirements: 13.1_

- [~] 17. Checkpoint – Full integration verification
  - Run `python manage.py migrate`, `python manage.py seed_data`, and `python manage.py collectstatic`
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 18. DRF request logging middleware
  - [~] 18.1 Implement `APIRequestLogMiddleware`
    - Wrap each request/response cycle; record `endpoint`, `method`, `status_code`, `latency_ms`, `ip_address`, `user` to `APIRequestLog`
    - Register middleware in `settings/base.py` after `SecurityMiddleware`
    - _Requirements: 10.5_
  - [ ]* 18.2 Write unit tests for logging middleware
    - Test that a GET request to `/api/weather/current/` creates one `APIRequestLog` entry with correct fields
    - _Requirements: 10.5_

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Unit and integration tests validate specific examples and edge cases
- The design has no Correctness Properties section, so property-based tests are not included
- All external API keys must remain in `.env` and never appear in source code or API responses
- The `seed_data` command must be idempotent (safe to run multiple times without duplicating records)

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2", "1.3", "1.4"] },
    { "id": 1, "tasks": ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7"] },
    { "id": 2, "tasks": ["2.8", "4.1"] },
    { "id": 3, "tasks": ["4.2", "4.3"] },
    { "id": 4, "tasks": ["4.4", "5.1", "5.2"] },
    { "id": 5, "tasks": ["5.3", "6.1", "6.2", "7.1", "7.2"] },
    { "id": 6, "tasks": ["6.3", "7.3", "9.1"] },
    { "id": 7, "tasks": ["9.2", "9.3", "9.4", "10.1", "10.2"] },
    { "id": 8, "tasks": ["9.5", "9.6", "10.3", "11.1", "11.2", "11.3", "11.4"] },
    { "id": 9, "tasks": ["12.1", "12.2", "18.1"] },
    { "id": 10, "tasks": ["12.3", "13.1", "13.2", "18.2"] },
    { "id": 11, "tasks": ["14.1", "14.2", "14.3", "14.4", "14.5"] },
    { "id": 12, "tasks": ["15.1", "16.1"] },
    { "id": 13, "tasks": ["15.2", "15.3", "15.4", "15.5"] },
    { "id": 14, "tasks": ["15.6"] }
  ]
}
```
