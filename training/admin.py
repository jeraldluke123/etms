from django.contrib import admin
from .models import Attendance, Enrollment, Feedback, Material, Program, Session

for m in (Program, Enrollment, Session, Attendance, Material, Feedback):
    admin.site.register(m)
