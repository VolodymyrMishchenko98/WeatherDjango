from django import forms


class CityForm(forms.Form):
    city = forms.CharField(
        label='Місто',
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Наприклад: Kyiv',
            'autocomplete': 'off',
            'id': 'id_city',
        }),
    )

    def clean_city(self):
        city = self.cleaned_data['city'].strip()
        if not city:
            raise forms.ValidationError('Введіть назву міста.')
        return city
