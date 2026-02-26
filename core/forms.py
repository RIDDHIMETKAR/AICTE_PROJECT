from django import forms
from .models import Order

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['caterer', 'event_date', 'event_location', 'number_of_guests']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}),
        }

from django.contrib.auth.forms import UserCreationForm
from .models import User, Vendor

class VendorRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=150)
    business_name = forms.CharField(max_length=200)
    contact_number = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows':3}), required=False)
    city = forms.CharField(max_length=100)
    price_per_plate = forms.DecimalField(max_digits=10, decimal_places=2)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

class CustomerRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)
