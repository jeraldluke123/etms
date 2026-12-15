"""Create demo users, departments, programs, sessions, scores. Run: python manage.py seed_demo"""
import os

from django.core.management.base import BaseCommand

from accounts.models import Department, User
from training.models import Attendance, Enrollment, Feedback, Material, Program, Session

PASSWORD = os.environ.get("DEMO_PASSWORD", "Demo@12345")


class Command(BaseCommand):
    help = "Load demo data"

    def handle(self, *args, **opts):
        if User.objects.filter(username="admin").exists():
            self.stdout.write("Demo data already loaded.")
            return
        depts = {n: Department.objects.create(name=n, description=f"{n} department")
                 for n in ["Human Resources", "Information Technology", "Finance", "Marketing", "Sales"]}
        admin = User.objects.create_superuser("admin", "admin@example.com", PASSWORD,
                                              first_name="Asha", last_name="HR")
        admin.department = depts["Human Resources"]; admin.save()

        trainers = []
        for u, f, l, spec in [("david", "David", "Kumar", "Technical"), ("meera", "Meera", "Nair", "Soft skills")]:
            trainers.append(User.objects.create_user(u, f"{u}@example.com", PASSWORD, first_name=f,
                            last_name=l, role="trainer", designation=spec + " trainer",
                            department=depts["Human Resources"]))
        emps = []
        for u, f, l, d in [("john", "John", "Mathew", "Information Technology"), ("priya", "Priya", "Sharma", "Finance"),
                           ("peter", "Peter", "D'Souza", "Marketing"), ("anita", "Anita", "Rao", "Sales"),
                           ("ravi", "Ravi", "Verma", "Information Technology"), ("sara", "Sara", "Khan", "Finance")]:
            emps.append(User.objects.create_user(u, f"{u}@example.com", PASSWORD, first_name=f, last_name=l,
                        role="employee", department=depts[d], designation="Executive", phone="9876543210"))

        today = dt.date.today()
        specs = [("Python Programming", "Technical", 0, 5, "Offline", "Room 101", "Ongoing", -5),
                 ("Data Analytics", "Technical", 0, 7, "Online", "https://meet.example.com/da", "Upcoming", 10),
                 ("Communication Skills", "Soft Skills", 1, 3, "Offline", "Room 202", "Completed", -30),
                 ("Leadership Development", "Management", 1, 5, "Online", "https://meet.example.com/ld", "Upcoming", 20),
                 ("Cybersecurity Awareness", "IT Security", 0, 2, "Online", "https://meet.example.com/cs", "Upcoming", 5)]
        progs = []
        for title, cat, t, days, mode, loc, st, off in specs:
            start = today + dt.timedelta(days=off)
            progs.append(Program.objects.create(
                title=title, category=cat, trainer=trainers[t], mode=mode, location=loc, status=st,
                description=f"{title} program for employees.", start_date=start,
                end_date=start + dt.timedelta(days=days - 1), max_participants=20))

        comm = progs[2]
        for i in range(3):
            s = Session.objects.create(program=comm, topic=f"Module {i+1}", date=comm.start_date + dt.timedelta(days=i),
                                       start_time=dt.time(10), end_time=dt.time(12))
            for k, e in enumerate(emps[:4]):
                Enrollment.objects.get_or_create(employee=e, program=comm)
                Attendance.objects.create(session=s, employee=e, present=not (k == 2 and i > 0))
        for e, score in zip(emps[:4], [85, 72, 35, 90]):
            en = Enrollment.objects.get(employee=e, program=comm)
            en.status, en.score = "Completed", score
            en.save()
        Feedback.objects.create(program=comm, employee=emps[0], rating=5, comments="Very useful.")
        Feedback.objects.create(program=comm, employee=emps[1], rating=4, comments="Good pace.")
        Material.objects.create(program=comm, title="Communication basics (reference)",
                                link="https://example.com/communication", uploaded_by=trainers[1])
        py = progs[0]
        for e in emps[:2] + emps[4:5]:
            Enrollment.objects.create(employee=e, program=py, status="In Progress")
        Session.objects.create(program=py, topic="Python basics", date=py.start_date,
                               start_time=dt.time(10), end_time=dt.time(12))
        Enrollment.objects.create(employee=emps[3], program=progs[1])
        self.stdout.write(self.style.SUCCESS(f"Demo data loaded. Password for every demo user: {PASSWORD}"))
