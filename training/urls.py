from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("programs/", views.program_list, name="program_list"),
    path("programs/add/", views.program_create, name="program_create"),
    path("programs/<int:pk>/", views.program_detail, name="program_detail"),
    path("programs/<int:pk>/edit/", views.program_edit, name="program_edit"),
    path("programs/<int:pk>/delete/", views.program_delete, name="program_delete"),
    path("programs/<int:pk>/enroll/", views.enroll_self, name="enroll_self"),
    path("programs/<int:pk>/sessions/add/", views.session_create, name="session_create"),
    path("programs/<int:pk>/materials/add/", views.material_add, name="material_add"),
    path("programs/<int:pk>/feedback/", views.feedback_create, name="feedback_create"),
    path("sessions/<int:pk>/delete/", views.session_delete, name="session_delete"),
    path("sessions/<int:pk>/attendance/", views.attendance_mark, name="attendance_mark"),
    path("materials/<int:pk>/delete/", views.material_delete, name="material_delete"),
    path("enrollments/", views.enrollment_list, name="enrollment_list"),
    path("enrollments/assign/", views.enrollment_assign, name="enrollment_assign"),
    path("enrollments/<int:pk>/result/", views.enrollment_result, name="enrollment_result"),
    path("enrollments/<int:pk>/delete/", views.enrollment_delete, name="enrollment_delete"),
    path("certificates/<int:pk>/", views.certificate, name="certificate"),
    path("my-attendance/", views.my_attendance, name="my_attendance"),
    path("trainer/overview/", views.trainer_overview, name="trainer_overview"),
    path("reports/", views.reports, name="reports"),
    path("verify/", views.verify_certificate, name="verify_certificate"),
]