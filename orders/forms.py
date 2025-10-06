from django import forms

class CartAddForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=20, initial=1)

class CheckoutForm(forms.Form):
    address = forms.CharField(widget=forms.Textarea)
    # Add payment fields as needed or integrate a payment gateway in production
