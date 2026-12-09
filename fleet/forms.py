from django import forms
from .models import FleetInquiry

class FleetInquiryForm(forms.ModelForm):
    class Meta:
        model = FleetInquiry
        fields = ['name', 'email', 'phone', 'vehicle_type', 'desired_range', 'fleet_size', 'specific_questions']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name or Company Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'inquiries@utucars.africa'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+254 7XX XXX XXX'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-select'}),
            'desired_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 250km'}),
            'fleet_size': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'specific_questions': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Ask us about routes, load capacity, or custom configurations...'}),
        }