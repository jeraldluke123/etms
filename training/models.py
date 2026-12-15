from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

PASS_MARK = 40


class Program(models.Model):
    CATEGORIES = [("Technical", "Technical"), ("Soft Skills", "Soft Skills"),
                  ("Management", "Management"), ("IT Security", "IT Security"),
                  ("Productivity", "Productivity")]
    MODES = [("Online", "Online"), ("Offline", "Offline")]
    STATUSES = [("Upcoming", "Upcoming"), ("Ongoing", "Ongoing"),
                ("Completed", "Completed"), ("Cancelled", "Cancelled")]

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=30, choices=CATEGORIES)
    trainer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="programs",
                                limit_choices_to={"role": "trainer"})
    start_date = models.DateField()
    end_date = models.DateField()
    mode = models.CharField(max_length=10, choices=MODES, default="Offline")
    max_participants = models.PositiveIntegerField(default=30, validators=[MinValueValidator(1)])
    location = models.CharField("Location / meeting link", max_length=200, blank=True)
    status = models.CharField(max_length=15, choices=STATUSES, default="Upcoming")

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return self.title

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1

    @property
    def seats_left(self):
        return max(self.max_participants - self.enrollments.count(), 0)


class Enrollment(models.Model):
    STATUSES = [("Assigned", "Assigned"), ("In Progress", "In Progress"), ("Completed", "Completed")]

    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name="enrollments", limit_choices_to={"role": "employee"})
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="enrollments")
    status = models.CharField(max_length=15, choices=STATUSES, default="Assigned")
    score = models.PositiveIntegerField(null=True, blank=True,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)],
                                        help_text="Assessment marks out of 100")
    remarks = models.CharField(max_length=255, blank=True)
    enrolled_on = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ("employee", "program")
        ordering = ["-enrolled_on"]

    def __str__(self):
        return f"{self.employee} -> {self.program}"

    @property
    def passed(self):
        return self.score is not None and self.score >= PASS_MARK

    @property
    def result(self):
        if self.score is None:
            return "Pending"
        return "Pass" if self.passed else "Fail"

    @property
    def attendance_pct(self):
        total = self.program.sessions.count()
        if not total:
            return 0
        present = Attendance.objects.filter(session__program=self.program,
                                            employee=self.employee, present=True).count()
        return round(present * 100 / total)

    @property
    def certificate_eligible(self):
        return self.status == "Completed" and self.passed

    @property
    def certificate_id(self):
        return f"ETMS-{self.pk:05d}"


class Session(models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="sessions")
    topic = models.CharField(max_length=150)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ["date", "start_time"]

    def __str__(self):
        return f"{self.program.title}: {self.topic}"


class Attendance(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="attendance")
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    present = models.BooleanField(default=False)

    class Meta:
        unique_together = ("session", "employee")


class Material(models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=150)
    file = models.FileField(upload_to="materials/", blank=True)
    link = models.URLField(blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    uploaded_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Feedback(models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="feedback")
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, f"{i} / 5") for i in range(1, 6)])
    comments = models.TextField(blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("program", "employee")
        ordering = ["-created_on"]
