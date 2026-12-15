from django import forms

from accounts.forms import BootstrapMixin
from accounts.models import User
from .models import Enrollment, Feedback, Material, Program, Session


def date_input():
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class ProgramForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Program
        fields = ["title", "description", "category", "trainer", "start_date", "end_date",
                  "mode", "max_participants", "location", "status"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3}),
                   "start_date": date_input(), "end_date": date_input()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["trainer"].queryset = User.objects.filter(role=User.TRAINER)

    def clean(self):
        data = super().clean()
        if data.get("start_date") and data.get("end_date") and data["end_date"] < data["start_date"]:
            self.add_error("end_date", "End date cannot be before the start date.")
        return data


class AssignForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["employee", "program"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["employee"].queryset = User.objects.filter(role=User.EMPLOYEE, is_active=True)
        self.fields["program"].queryset = Program.objects.exclude(status__in=["Completed", "Cancelled"])

    def clean(self):
        data = super().clean()
        program = data.get("program")
        if program and program.seats_left == 0:
            raise forms.ValidationError("This program is full (maximum participants reached).")
        return data


class ResultForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["status", "score", "remarks"]


class SessionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Session
        fields = ["topic", "date", "start_time", "end_time"]
        widgets = {"date": date_input(),
                   "start_time": forms.TimeInput(attrs={"type": "time"}),
                   "end_time": forms.TimeInput(attrs={"type": "time"})}

    def clean(self):
        data = super().clean()
        if data.get("start_time") and data.get("end_time") and data["end_time"] <= data["start_time"]:
            self.add_error("end_time", "End time must be after the start time.")
        return data


class MaterialForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Material
        fields = ["title", "file", "link"]

    def clean(self):
        data = super().clean()
        if not data.get("file") and not data.get("link"):
            raise forms.ValidationError("Upload a file or give a link.")
        return data


class FeedbackForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["rating", "comments"]
        widgets = {"comments": forms.Textarea(attrs={"rows": 3})}
