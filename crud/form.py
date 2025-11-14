from django import forms
from .models import User, Blog, BlogContent, EmailOTP

class LoginForm(forms.Form):
    
    username = forms.CharField(max_length=150, label='Username')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')
    
    class Meta:
        model = User
        fields = ['username', 'password']
        
class AdminLoginForm(forms.Form):
    
    username = forms.CharField(max_length=150, label='Username')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')
    
    class Meta:
        model = User
        fields = ['username', 'password']

class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ['title', 'author' , 'slug', 'status']

class BlogContentForm(forms.ModelForm):
    # Checkbox fields to let user select which fields they want
    use_heading = forms.BooleanField(required=False, label='Add Heading')
    use_textarea = forms.BooleanField(required=False, label='Add Text Area')
    use_editor = forms.BooleanField(required=False, label='Add Text Editor')
    use_image = forms.BooleanField(required=False, label='Add Image')
    use_button = forms.BooleanField(required=False, label='Add Button')
    
    class Meta:
        model = BlogContent
        fields = ['blog', 'order', 'heading_text', 'textarea_content', 
                  'editor_content', 'image_url', 'button_text', 'button_link']
        widgets = {
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'heading_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter heading text'}),
            'textarea_content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter plain text'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/image.jpg'}),
            'button_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Button text'}),
            'button_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
        }
        
class EmailForm(forms.Form): 
    email = forms.EmailField(label='Your Email Address', max_length=254)





class UserRegistrationForm(forms.Form):
    name = forms.CharField(max_length=30)
    username = forms.CharField(max_length=30)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    
    class Meta:
        model = User
        fields = ['name', 'username', 'email', 'password']

class OTPVerificationForm(forms.Form):
    email = forms.EmailField()
    otp = forms.CharField(max_length=6)
    
    class Meta:
        model = EmailOTP
        fields = ['email', 'otp']
