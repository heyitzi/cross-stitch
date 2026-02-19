from django import forms


class PatternForm(forms.Form):
    image = forms.ImageField()
    grid_size = forms.IntegerField(min_value=10, max_value=200, initial=50)
    max_colors = forms.IntegerField(min_value=2, max_value=256, initial=32)
