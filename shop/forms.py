from django import forms
from .models import CustomUser, Order
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    mobile = forms.CharField(required=True)
    address = forms.CharField(widget=forms.Textarea, required=True)
    pincode = forms.CharField(required=True)

    class Meta:
        model = CustomUser
        fields = ('username','email','mobile','address','pincode','password1','password2')

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name','email','mobile','address','pincode']



class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'mobile', 'address', 'pincode']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control custom-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-control custom-input'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control custom-input'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control custom-input'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control custom-input'}),
        }


from django import forms

class ContactForm(forms.Form):
    name = forms.CharField(max_length=120, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Your full name'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control', 'placeholder': 'Your email address'
    }))
    subject = forms.CharField(max_length=150, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Subject'
    }))
    message = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control', 'rows': 6, 'placeholder': 'Type your message here...'
    }))


