from django import forms
from .models import Review

class SearchForm(forms.Form):
    q = forms.CharField(label="Search books", max_length=100, required=False)

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.Select(attrs={"class": "form-select"}),
            "comment": forms.Textarea(attrs={"rows": 4}),
        }
