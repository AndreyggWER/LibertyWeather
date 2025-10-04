import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class NASAPowerAPI:
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"

    # Основные параметры погоды
    WEATHER_PARAMETERS = [
        'T2M',  # Температура на 2 метрах (°C)
        'T2M_MAX',  # Максимальная температура
        'T2M_MIN',  # Минимальная температура
        'PRECTOTCORR',  # Осадки (мм/день)
        'RH2M',  # Влажность на 2 метрах (%)
        'PS',  # Давление на поверхности (кПа)
        'WS2M',  # Скорость ветра на 2 метрах (м/с)
        'ALLSKY_SFC_SW_DWN',  # Солнечная радиация
    ]

    # Параметры для УФ-индекса
    UV_PARAMETERS = ['ALLSKY_SFC_UV_INDEX']

    # Координаты по умолчанию (Шымкент)
    DEFAULT_COORDS = {
        'latitude': 42.3417,
        'longitude': 69.5901
    }

    @classmethod
    def get_weather_data(cls, start_date: str, end_date: str,
                         latitude: float = None, longitude: float = None) -> Optional[Dict]:
        """Получение данных о погоде из NASA POWER API"""
        if latitude is None or longitude is None:
            latitude = cls.DEFAULT_COORDS['latitude']
            longitude = cls.DEFAULT_COORDS['longitude']

        params = {
            'parameters': ','.join(cls.WEATHER_PARAMETERS),
            'community': 'AG',
            'longitude': longitude,
            'latitude': latitude,
            'start': start_date,
            'end': end_date,
            'format': 'JSON'
        }

        try:
            response = requests.get(cls.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Ошибка при запросе к NASA API: {e}")
            return None

    @classmethod
    def get_uv_data(cls, start_date: str, end_date: str,
                    latitude: float = None, longitude: float = None) -> Optional[Dict]:
        """Получение данных об УФ-излучении"""
        if latitude is None or longitude is None:
            latitude = cls.DEFAULT_COORDS['latitude']
            longitude = cls.DEFAULT_COORDS['longitude']

        params = {
            'parameters': ','.join(cls.UV_PARAMETERS),
            'community': 'SB',
            'longitude': longitude,
            'latitude': latitude,
            'start': start_date,
            'end': end_date,
            'format': 'JSON'
        }

        try:
            response = requests.get(cls.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Ошибка при запросе УФ-данных: {e}")
            return None

    @classmethod
    def get_current_weather(cls, latitude: float = None, longitude: float = None) -> Optional[Dict]:
        """Получение текущей погоды"""
        today = datetime.now().strftime("%Y%m%d")
        data = cls.get_weather_data(today, today, latitude, longitude)

        if not data or 'properties' not in data:
            return None

        return cls._process_current_weather(data)

    @classmethod
    def get_monthly_forecast(cls, year: int, month: int,
                             latitude: float = None, longitude: float = None) -> List[Dict]:
        """Получение прогноза на месяц"""
        start_date = f"{year}{month:02d}01"

        # Определяем последний день месяца
        if month == 12:
            end_date = f"{year + 1}0101"
        else:
            end_date = f"{year}{month + 1:02d}01"

        data = cls.get_weather_data(start_date, end_date, latitude, longitude)
        if not data or 'properties' not in data:
            return []

        return cls._process_monthly_data(data)

    @classmethod
    def get_10day_forecast(cls, latitude: float = None, longitude: float = None) -> List[Dict]:
        """Получение прогноза на 10 дней"""
        today = datetime.now()
        start_date = today.strftime("%Y%m%d")
        end_date = (today + timedelta(days=10)).strftime("%Y%m%d")

        data = cls.get_weather_data(start_date, end_date, latitude, longitude)
        if not data or 'properties' not in data:
            return []

        return cls._process_daily_data(data)

    @classmethod
    def get_uv_forecast(cls, days: int = 7, latitude: float = None, longitude: float = None) -> List[Dict]:
        """Получение прогноза УФ-индекса"""
        today = datetime.now()
        start_date = today.strftime("%Y%m%d")
        end_date = (today + timedelta(days=days)).strftime("%Y%m%d")

        data = cls.get_uv_data(start_date, end_date, latitude, longitude)
        if not data or 'properties' not in data:
            return []

        return cls._process_uv_data(data)

    @classmethod
    def _process_current_weather(cls, data: Dict) -> Dict:
        """Обработка данных текущей погоды"""
        parameters = data.get('properties', {}).get('parameter', {})
        today = datetime.now().strftime("%Y%m%d")

        return {
            'temperature': parameters.get('T2M', {}).get(today),
            'humidity': parameters.get('RH2M', {}).get(today),
            'pressure': parameters.get('PS', {}).get(today),
            'wind_speed': parameters.get('WS2M', {}).get(today),
            'precipitation': parameters.get('PRECTOTCORR', {}).get(today),
        }

    @classmethod
    def _process_monthly_data(cls, data: Dict) -> List[Dict]:
        """Обработка месячных данных"""
        processed_data = []
        parameters = data.get('properties', {}).get('parameter', {})

        dates = list(parameters.get('T2M', {}).keys())

        for date_str in dates:
            day_data = {
                'date': date_str,
                'day': int(date_str[6:8]),
                'temperature': parameters.get('T2M', {}).get(date_str),
                'temp_max': parameters.get('T2M_MAX', {}).get(date_str),
                'temp_min': parameters.get('T2M_MIN', {}).get(date_str),
                'precipitation': parameters.get('PRECTOTCORR', {}).get(date_str),
                'humidity': parameters.get('RH2M', {}).get(date_str),
                'pressure': parameters.get('PS', {}).get(date_str),
                'wind_speed': parameters.get('WS2M', {}).get(date_str),
            }

            # Определяем тип погоды
            day_data['weather_type'] = cls._determine_weather_type(day_data)
            processed_data.append(day_data)

        return processed_data

    @classmethod
    def _process_daily_data(cls, data: Dict) -> List[Dict]:
        """Обработка дневных данных"""
        return cls._process_monthly_data(data)

    @classmethod
    def _process_uv_data(cls, data: Dict) -> List[Dict]:
        """Обработка данных УФ-индекса"""
        processed_data = []
        parameters = data.get('properties', {}).get('parameter', {})

        dates = list(parameters.get('ALLSKY_SFC_UV_INDEX', {}).keys())

        for date_str in dates:
            uv_data = {
                'date': date_str,
                'uv_index': parameters.get('ALLSKY_SFC_UV_INDEX', {}).get(date_str),
            }
            processed_data.append(uv_data)

        return processed_data

    @classmethod
    def _determine_weather_type(cls, day_data: Dict) -> str:
        """Определение типа погоды на основе данных"""
        precip = day_data.get('precipitation', 0)
        temp = day_data.get('temperature', 20)

        if precip > 5:
            return 'rain'
        elif precip > 0.1:
            return 'cloud'
        elif temp > 25:
            return 'sun'
        else:
            return 'cloud'