from datetime import datetime

import requests
from decouple import config


class OpenWeatherError(Exception):
    pass


class CityNotFound(OpenWeatherError):
    pass


class InvalidAPIKey(OpenWeatherError):
    pass


class APIUnavailable(OpenWeatherError):
    pass


def _get_openweather_data(endpoint, city):
    api_key = config('OPENWEATHER_API_KEY', default='')
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric',
        'lang': 'uk',
    }

    try:
        response = requests.get(endpoint, params=params, timeout=5)
    except requests.RequestException as exc:
        raise APIUnavailable from exc

    if response.status_code == 404:
        raise CityNotFound
    if response.status_code == 401:
        raise InvalidAPIKey
    if response.status_code >= 400:
        raise APIUnavailable

    return response.json()


def get_current_weather(city):
    data = _get_openweather_data('https://api.openweathermap.org/data/2.5/weather', city)
    weather = data['weather'][0]
    main = data['main']
    wind = data.get('wind', {})

    return {
        'city': data.get('name', city),
        'country': data.get('sys', {}).get('country'),
        'temp': round(main['temp']),
        'feels_like': round(main['feels_like']),
        'temp_min': round(main['temp_min']),
        'temp_max': round(main['temp_max']),
        'humidity': main['humidity'],
        'pressure': main['pressure'],
        'wind_speed': round(wind.get('speed', 0), 1),
        'description': weather['description'].capitalize(),
        'icon': weather['icon'],
    }


def get_forecast(city):
    data = _get_openweather_data('https://api.openweathermap.org/data/2.5/forecast', city)
    by_date = {}

    for item in data['list']:
        date = item['dt_txt'][:10]
        if date not in by_date:
            by_date[date] = item

    days = []
    for item in sorted(by_date.values(), key=lambda value: value['dt_txt'])[:5]:
        weather = item['weather'][0]
        main = item['main']
        wind = item.get('wind', {})
        forecast_date = datetime.fromisoformat(item['dt_txt'])

        days.append({
            'date': forecast_date.strftime('%d.%m.%Y'),
            'day_name': forecast_date.strftime('%A'),
            'time': forecast_date.strftime('%H:%M'),
            'temp': round(main['temp']),
            'feels_like': round(main['feels_like']),
            'temp_min': round(main['temp_min']),
            'temp_max': round(main['temp_max']),
            'humidity': main['humidity'],
            'pressure': main['pressure'],
            'wind_speed': round(wind.get('speed', 0), 1),
            'description': weather['description'].capitalize(),
            'icon': weather['icon'],
        })

    return {
        'city': data.get('city', {}).get('name', city),
        'country': data.get('city', {}).get('country'),
        'days': days,
    }
