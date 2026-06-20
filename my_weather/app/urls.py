from django.urls import path

from .views import FavoriteToggleView, ForecastView, WeatherResultView, WeatherView

urlpatterns = [
    path('', WeatherView.as_view(), name='home'),
    path('weather/', WeatherResultView.as_view(), name='weather_result'),
    path('forecast/<str:city>/', ForecastView.as_view(), name='forecast'),
    path('favorite/<str:city>/toggle/', FavoriteToggleView.as_view(), name='favorite_toggle'),
]
