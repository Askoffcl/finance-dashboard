from django import forms
from .models import Transaction


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['date', 'description', 'category', 'transaction_type', 'amount']

        widgets = {
            'date': forms.DateInput(attrs={
                'class': 'form-control shadow-sm',
                'type': 'date'
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Enter description'
            }),
            'category': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Enter category'
            }),
            'transaction_type': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Enter amount',
                'step': '0.01'
            }),
        }