import re
from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False)          # hidden box: only robots fill it

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']

    def clean_phone(self):
        p = self.cleaned_data['phone'].strip()
        if not re.fullmatch(r'[+\d][\d\s().-]{5,28}', p):
            raise forms.ValidationError('Please enter a valid phone number.')
        return p

    def clean_subject(self):
        return ' '.join(self.cleaned_data['subject'].split())
