from django import forms
from .models import *
from django.contrib.auth.forms import UserCreationForm

class NotesForm(forms.ModelForm):
    class Meta:
        model = Notes
        fields = ['title','description']

class DateInput(forms.DateInput):
    input_type = 'date'
    
class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        widgets = {'due':DateInput()} 
        fields = ['subject','tittle','description','due','is_finished']

class Dashboardfom(forms.Form):
    text = forms.CharField(max_length=100,label="enter your search : ")

class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ['title','is_finished']

class conversionform(forms.Form):
    CHOICES = [('length','Length'),('mass','Mass')]
    measurement = forms.ChoiceField(choices=CHOICES, widget=forms.RadioSelect)

class conversionlengthform(forms.Form):
    CHOICES = [('yard','Yard'),('foot','Foot')]
    input = forms.CharField(required=False,label=False,widget=forms.TextInput(attrs={'type':'number','placeholder':'Enter the Number'}))
    measure1 = forms.ChoiceField(
        choices=CHOICES, widget=forms.Select
    )
    measure2 = forms.ChoiceField(
        choices=CHOICES, widget=forms.Select
    )
class conversionmassform(forms.Form):
    CHOICES = [('pound','Pound'),('kilogram','Kilogram')]
    input = forms.CharField(required=False,label=False,widget=forms.TextInput(attrs={'type':'number','placeholder':'Enter the Number'}))
    measure1 = forms.ChoiceField(
       choices=CHOICES, widget=forms.Select
    )
    measure2 = forms.ChoiceField(
        choices=CHOICES, widget=forms.Select
    )

class UserRegisterationForm(UserCreationForm):
    class Meta:
        model = User
        fields = {'username','password1','password2'}

class TranslationForm(forms.Form):
    word = forms.CharField(label="Word", max_length=100)
    language = forms.ChoiceField(
        label="Language",
        choices=[
            ('hi', 'Hindi'),
            ('es', 'Spanish'),
            ('fr', 'French'),
            ('de', 'German'),
        ]
    )

