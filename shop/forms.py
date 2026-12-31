from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

class CheckoutForm(forms.Form):
    address = forms.CharField(label="Shipping address", max_length=1000,
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Street, city, postal code, country"}))

class ProfileForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "email")
