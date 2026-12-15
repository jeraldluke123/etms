import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required
from accounts.models import Department, User
from .forms import (AssignForm, FeedbackForm, MaterialForm, ProgramForm,
                    ResultForm, SessionForm)
from .models import Attendance, Enrollment, Feedback, Material, Program, Session

A, T, E = User.ADMIN, User.TRAINER, User.EMPLOYEE


def check_manage(user, program):
    """Admin, or the trainer who owns the program."""
    if user.role == A or (user.role == T and program.trainer_id == user.id):
        return
    raise PermissionDenied


# ------------------------------------------------------------------ dashboard
@login_required
def dashboard(request):
    user = request.user
    ctx = {}
    if user.role == A:
        by_status = Enrollment.objects.values("status").annotate(n=Count("id"))
        by_dept = (Department.objects.annotate(n=Count("members__enrollments"))
                   .values_list("name", "n"))
        completed = Enrollment.objects.filter(status="Completed").count()
        total_enr = Enrollment.objects.count()
        ctx.update(
            template="training/dashboard_admin.html",
            stats={
                "employees": User.objects.filter(role=E).count(),
                "trainers": User.objects.filter(role=T).count(),
                "programs": Program.objects.count(),
                "enrollments": total_enr,
                "completed": completed,
                "certificates": sum(1 for e in Enrollment.objects.filter(status="Completed")
                                    if e.passed),
                "completion_rate": round(completed * 100 / total_enr) if total_enr else 0,
                "avg_rating": Feedback.objects.aggregate(a=Avg("rating"))["a"],
            },
            upcoming=Program.objects.filter(start_date__gte=timezone.localdate())
                            .order_by("start_date")[:5],
            status_json=json.dumps({r["status"]: r["n"] for r in by_status}),
            dept_json=json.dumps(dict(by_dept)),
        )
    elif user.role == T:
        ctx.update(template="training/dashboard_trainer.html",
                   programs=user.programs.annotate(n=Count("enrollments")))
    else:
        enr = user.enrollments.select_related("program", "program__trainer")
        ctx.update(template="training/dashboard_employee.html", enrollments=enr,
                   done=enr.filter(status="Completed").count(), total=enr.count())
    return render(request, ctx.pop("template"), ctx)


# ------------------------------------------------------------------ programs
@login_required
def program_list(request):
    programs = Program.objects.select_related("trainer").annotate(enrolled=Count("enrollments"))
    q = request.GET.get("q", "").strip()
    f = {k: request.GET.get(k, "") for k in ("category", "status", "mode")}
    if q:
        programs = programs.filter(Q(title__icontains=q) | Q(description__icontains=q) |
                                   Q(trainer__first_name__icontains=q))
    for k, v in f.items():
        if v:
            programs = programs.filter(**{k: v})
    if request.user.role == T and request.GET.get("mine"):
        programs = programs.filter(trainer=request.user)
    return render(request, "training/program_list.html", {
        "programs": programs, "q": q, "f": f,
        "categories": Program.CATEGORIES, "statuses": Program.STATUSES, "modes": Program.MODES})


@login_required
def program_detail(request, pk):
    program = get_object_or_404(Program.objects.select_related("trainer"), pk=pk)
    user = request.user
    enrollment = None
    if user.role == E:
        enrollment = Enrollment.objects.filter(program=program, employee=user).first()
    can_manage = user.role == A or (user.role == T and program.trainer_id == user.id)
    return render(request, "training/program_detail.html", {
        "program": program, "enrollment": enrollment, "can_manage": can_manage,
        "enrollments": program.enrollments.select_related("employee") if can_manage else None,
        "sessions": program.sessions.all(),
        "materials": program.materials.all() if (can_manage or enrollment) else None,
        "feedback": program.feedback.select_related("employee") if user.role == A else None,
        "avg_rating": program.feedback.aggregate(a=Avg("rating"))["a"],
        "can_feedback": bool(enrollment and not Feedback.objects.filter(
            program=program, employee=user).exists())})


@role_required(A)
def program_create(request):
    form = ProgramForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        program = form.save()
        messages.success(request, "Training program created.")
        return redirect("program_detail", pk=program.pk)
    return render(request, "form.html", {"form": form, "title": "Create training program"})


@role_required(A)
def program_edit(request, pk):
    program = get_object_or_404(Program, pk=pk)
    form = ProgramForm(request.POST or None, instance=program)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Training program updated.")
        return redirect("program_detail", pk=pk)
    return render(request, "form.html", {"form": form, "title": f"Edit {program.title}"})


@role_required(A)
def program_delete(request, pk):
    program = get_object_or_404(Program, pk=pk)
    if request.method == "POST":
        program.delete()
        messages.success(request, "Training program deleted.")
        return redirect("program_list")
    return render(request, "confirm_delete.html", {"object": program.title, "cancel": "program_list"})


# ------------------------------------------------------------------ enrollment
@login_required
def enrollment_list(request):
    user = request.user
    qs = Enrollment.objects.select_related("employee", "program", "program__trainer")
    if user.role == E:
        qs = qs.filter(employee=user)
    elif user.role == T:
        qs = qs.filter(program__trainer=user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        qs = qs.filter(Q(employee__first_name__icontains=q) | Q(employee__username__icontains=q) |
                       Q(program__title__icontains=q))
    if status:
        qs = qs.filter(status=status)
    return render(request, "training/enrollment_list.html", {
        "enrollments": qs, "q": q, "status": status, "statuses": Enrollment.STATUSES})


@role_required(A)
def enrollment_assign(request):
    form = AssignForm(request.POST or None, initial={"program": request.GET.get("program")})
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Employee assigned to training.")
        return redirect("enrollment_list")
    return render(request, "form.html", {"form": form, "title": "Assign training to employee"})


@role_required(E)
def enroll_self(request, pk):
    program = get_object_or_404(Program, pk=pk)
    if request.method != "POST":
        return redirect("program_detail", pk=pk)
    if program.status in ("Completed", "Cancelled"):
        messages.error(request, "Enrolment is closed for this program.")
    elif Enrollment.objects.filter(employee=request.user, program=program).exists():
        messages.warning(request, "You are already enrolled.")
    elif program.seats_left == 0:
        messages.error(request, "Sorry, this program is full.")
    else:
        Enrollment.objects.create(employee=request.user, program=program)
        messages.success(request, "You are enrolled.")
    return redirect("program_detail", pk=pk)


@role_required(A, T)
def enrollment_result(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    check_manage(request.user, enrollment.program)
    form = ResultForm(request.POST or None, instance=enrollment)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Result saved.")
        return redirect("program_detail", pk=enrollment.program_id)
    return render(request, "form.html", {
        "form": form, "title": f"Evaluate {enrollment.employee.display_name}"})


@login_required
def enrollment_delete(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    user = request.user
    own = user.role == E and enrollment.employee_id == user.id and enrollment.status == "Assigned"
    if not (user.role == A or own):
        raise PermissionDenied
    if request.method == "POST":
        enrollment.delete()
        messages.success(request, "Enrolment removed.")
        return redirect("enrollment_list")
    return render(request, "confirm_delete.html", {
        "object": f"{enrollment.employee.display_name} in {enrollment.program.title}",
        "cancel": "enrollment_list"})


# ------------------------------------------------------------------ sessions & attendance
@role_required(A, T)
def session_create(request, pk):
    program = get_object_or_404(Program, pk=pk)
    check_manage(request.user, program)
    form = SessionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        s = form.save(commit=False)
        s.program = program
        s.save()
        messages.success(request, "Session scheduled.")
        return redirect("program_detail", pk=pk)
    return render(request, "form.html", {"form": form, "title": f"Schedule session: {program.title}"})


@role_required(A, T)
def session_delete(request, pk):
    session = get_object_or_404(Session, pk=pk)
    check_manage(request.user, session.program)
    if request.method == "POST":
        pid = session.program_id
        session.delete()
        messages.success(request, "Session deleted.")
        return redirect("program_detail", pk=pid)
    return render(request, "confirm_delete.html", {"object": str(session),
                                                   "cancel": "program_list"})


@role_required(A, T)
def attendance_mark(request, pk):
    session = get_object_or_404(Session.objects.select_related("program"), pk=pk)
    check_manage(request.user, session.program)
    enrollments = session.program.enrollments.select_related("employee")
    if request.method == "POST":
        present_ids = set(map(int, request.POST.getlist("present")))
        for e in enrollments:
            Attendance.objects.update_or_create(
                session=session, employee=e.employee,
                defaults={"present": e.employee_id in present_ids})
        messages.success(request, "Attendance saved.")
        return redirect("program_detail", pk=session.program_id)
    marked = dict(session.attendance.values_list("employee_id", "present"))
    rows = [(e.employee, marked.get(e.employee_id, False)) for e in enrollments]
    return render(request, "training/attendance.html", {"session": session, "rows": rows})


# ------------------------------------------------------------------ materials & feedback
@role_required(A, T)
def material_add(request, pk):
    program = get_object_or_404(Program, pk=pk)
    check_manage(request.user, program)
    form = MaterialForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        m = form.save(commit=False)
        m.program, m.uploaded_by = program, request.user
        m.save()
        messages.success(request, "Material added.")
        return redirect("program_detail", pk=pk)
    return render(request, "form.html", {"form": form, "title": f"Add material: {program.title}",
                                         "multipart": True})


@role_required(A, T)
def material_delete(request, pk):
    material = get_object_or_404(Material, pk=pk)
    check_manage(request.user, material.program)
    if request.method == "POST":
        pid = material.program_id
        material.delete()
        messages.success(request, "Material deleted.")
        return redirect("program_detail", pk=pid)
    return render(request, "confirm_delete.html", {"object": material.title, "cancel": "program_list"})


@role_required(E)
def feedback_create(request, pk):
    program = get_object_or_404(Program, pk=pk)
    if not Enrollment.objects.filter(program=program, employee=request.user).exists():
        raise PermissionDenied
    if Feedback.objects.filter(program=program, employee=request.user).exists():
        messages.warning(request, "You have already given feedback.")
        return redirect("program_detail", pk=pk)
    form = FeedbackForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        fb = form.save(commit=False)
        fb.program, fb.employee = program, request.user
        fb.save()
        messages.success(request, "Thank you for your feedback.")
        return redirect("program_detail", pk=pk)
    return render(request, "form.html", {"form": form, "title": f"Feedback: {program.title}"})


# ------------------------------------------------------------------ certificates
@login_required
def certificate(request, pk):
    e = get_object_or_404(Enrollment.objects.select_related("employee", "program", "program__trainer"), pk=pk)
    if request.user.role != A and e.employee_id != request.user.id:
        raise PermissionDenied
    if not e.certificate_eligible:
        messages.error(request, "Certificate is available after completing the training with a passing score.")
        return redirect("enrollment_list")
    return render(request, "training/certificate.html", {"e": e, "company": "Acme Corporation"})


def verify_certificate(request):
    """Public page: anyone can verify a certificate ID."""
    cid = request.GET.get("id", "").strip().upper()
    found = None
    if cid.startswith("ETMS-") and cid[5:].isdigit():
        found = Enrollment.objects.select_related("employee", "program").filter(pk=int(cid[5:])).first()
        if found and not found.certificate_eligible:
            found = None
    return render(request, "training/verify.html", {"cid": cid, "found": found})# ------------------------------------------------------------------ role-specific pages
@role_required(E)
def my_attendance(request):
    """Employee: attendance per session for every program I am enrolled in."""
    rows = []
    for e in request.user.enrollments.select_related("program"):
        marked = dict(Attendance.objects.filter(employee=request.user, session__program=e.program)
                      .values_list("session_id", "present"))
        details = [(s, marked.get(s.id)) for s in e.program.sessions.all()]  # None = not marked yet
        rows.append({"enrollment": e, "details": details,
                     "present": sum(1 for _, v in details if v), "total": len(details)})
    return render(request, "training/my_attendance.html", {"rows": rows})


@role_required(T)
def trainer_overview(request):
    """Trainer: attendance and marks of all participants in my programs."""
    programs = request.user.programs.prefetch_related("enrollments__employee", "sessions")
    return render(request, "training/trainer_overview.html", {"programs": programs})


@role_required(A)
def reports(request):
    """Admin: summary per program and per employee."""
    summary = []
    for p in Program.objects.select_related("trainer").prefetch_related("enrollments"):
        enr = list(p.enrollments.all())
        scores = [e.score for e in enr if e.score is not None]
        summary.append({
            "program": p, "participants": len(enr),
            "avg_attendance": round(sum(e.attendance_pct for e in enr) / len(enr)) if enr else 0,
            "avg_score": round(sum(scores) / len(scores)) if scores else None,
            "passed": sum(1 for e in enr if e.passed),
            "failed": sum(1 for e in enr if e.score is not None and not e.passed)})
    enrollments = Enrollment.objects.select_related("employee", "program").order_by("employee__first_name")
    return render(request, "training/reports.html", {"summary": summary, "enrollments": enrollments})
