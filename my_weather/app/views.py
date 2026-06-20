from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import TemplateView

from .forms import CityForm
from .services import APIUnavailable, CityNotFound, InvalidAPIKey, get_current_weather, get_forecast


class WeatherView(TemplateView):
    template_name = 'app/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CityForm()
        context['favorite_cities'] = self.request.session.get('favorite_cities', [])
        return context


class WeatherResultView(View):
    def get(self, request):
        city = request.GET.get('city')
        if city:
            context = {'form': CityForm(initial={'city': city})}
            try:
                weather = get_current_weather(city)
            except CityNotFound:
                messages.error(request, f'Місто "{city}" не знайдено.')
            except InvalidAPIKey:
                messages.error(request, 'OpenWeatherMap API ключ недійсний або не налаштований.')
            except APIUnavailable:
                messages.error(request, 'OpenWeatherMap API тимчасово недоступний. Спробуйте пізніше.')
            else:
                favorite_cities = request.session.get('favorite_cities', [])
                context['weather'] = weather
                context['is_favorite'] = city in favorite_cities
            return render(request, 'app/result.html', context)
        return redirect('home')

    def post(self, request):
        form = CityForm(request.POST)
        if not form.is_valid():
            return render(request, 'app/result.html', {'form': form})

        city = form.cleaned_data['city']
        context = {'form': CityForm(initial={'city': city})}

        try:
            weather = get_current_weather(city)
        except CityNotFound:
            messages.error(request, f'Місто "{city}" не знайдено.')
        except InvalidAPIKey:
            messages.error(request, 'OpenWeatherMap API ключ недійсний або не налаштований.')
        except APIUnavailable:
            messages.error(request, 'OpenWeatherMap API тимчасово недоступний. Спробуйте пізніше.')
        else:
            favorite_cities = request.session.get('favorite_cities', [])
            context['weather'] = weather
            context['is_favorite'] = city in favorite_cities

        return render(request, 'app/result.html', context)


class FavoriteToggleView(View):
    def post(self, request, city):
        favorite_cities = request.session.get('favorite_cities', [])
        if city in favorite_cities:
            favorite_cities.remove(city)
            request.session['favorite_cities'] = favorite_cities
            messages.success(request, f'Місто "{city}" видалено з улюблених.')
        else:
            favorite_cities.append(city)
            request.session['favorite_cities'] = favorite_cities
            messages.success(request, f'Місто "{city}" додано в улюблені.')
        return HttpResponseRedirect(f'/weather/?city={city}')


class ForecastView(View):
    def get(self, request, city):
        context = {'city': city, 'form': CityForm(initial={'city': city})}

        try:
            context['forecast'] = get_forecast(city)
        except CityNotFound:
            messages.error(request, f'Місто "{city}" не знайдено.')
        except InvalidAPIKey:
            messages.error(request, 'OpenWeatherMap API ключ недійсний або не налаштований.')
        except APIUnavailable:
            messages.error(request, 'OpenWeatherMap API тимчасово недоступний. Спробуйте пізніше.')

        return render(request, 'app/forecast.html', context)
