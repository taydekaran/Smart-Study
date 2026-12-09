
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class StudentRegistrationForm(UserCreationForm):

    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    mobile = forms.CharField(max_length=15)

    student_class = forms.ChoiceField(
        choices=[
            (i, f"Class {i}") for i in range(1, 13)
        ]
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "mobile",
            "student_class",
            "password1",
            "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            css_class = (
                "form-select"
                if name == "student_class"
                else "form-control"
            )

            field.widget.attrs.update({
                "class": css_class,
                "placeholder": field.label
            })

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


# Student Registration Form
class StudentRegistrationForm(UserCreationForm):

    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    mobile = forms.CharField(max_length=15)

    student_class = forms.ChoiceField(
        choices=[
            (i, f"Class {i}") for i in range(1, 13)
        ]
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "mobile",
            "student_class",
            "password1",
            "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            css_class = (
                "form-select"
                if name == "student_class"
                else "form-control"
            )

            field.widget.attrs.update({
                "class": css_class,
                "placeholder": field.label
            })


# Student Login Form
class StudentLoginForm(AuthenticationForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({
                "class": "form-control",
                "placeholder": field.label
            })

