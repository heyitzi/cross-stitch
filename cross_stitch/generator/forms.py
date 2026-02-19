from django import forms


class PatternForm(forms.Form):
    SIZE_MODE_CHOICES = [("grid", "Grid size"), ("fabric", "Fabric size")]

    image = forms.ImageField()
    size_mode = forms.ChoiceField(choices=SIZE_MODE_CHOICES, initial="grid")
    grid_size = forms.IntegerField(min_value=10, max_value=200, initial=50)
    fabric_width_cm = forms.FloatField(min_value=5, max_value=100, required=False)
    fabric_height_cm = forms.FloatField(min_value=5, max_value=100, required=False)
    aida_count = forms.IntegerField(min_value=11, max_value=18, required=False)
    max_colors = forms.IntegerField(min_value=2, max_value=256, initial=32)
    is_private = forms.BooleanField(required=False)

    def clean(self):
        cleaned_data = super().clean()
        size_mode = cleaned_data.get("size_mode")

        if size_mode == "fabric":
            width_cm = cleaned_data.get("fabric_width_cm")
            height_cm = cleaned_data.get("fabric_height_cm")
            aida_count = cleaned_data.get("aida_count")

            if width_cm is None or height_cm is None or aida_count is None:
                raise forms.ValidationError(
                    "Fabric width, height, and aida count are required for fabric sizing."
                )

            stitches_per_cm = aida_count / 2.54
            grid_size = int(min(width_cm, height_cm) * stitches_per_cm)

            if grid_size < 10 or grid_size > 200:
                raise forms.ValidationError(
                    "Calculated grid size must be between 10 and 200 stitches per side."
                )

            cleaned_data["grid_size"] = grid_size

        return cleaned_data
