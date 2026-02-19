from django import forms


class PatternForm(forms.Form):
    image = forms.ImageField()
    grid_size = forms.IntegerField(min_value=10, max_value=200, initial=50)
    color_step = forms.IntegerField(min_value=8, max_value=64, initial=32)
