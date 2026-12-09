
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.contrib import messages

from .forms import StudentRegistrationForm, StudentLoginForm
from .models import (
    StudentProfile,
    Subject,
    StudyMaterial,
    Quiz,
    Question,
    QuizAttempt,
    QuizAnswer,
    StudyTask,
)


# ==================================
# STUDENT PROFILE HELPER
# ==================================

def get_student_profile(user):
    """
    Get the logged-in user's profile.
    Create a temporary default profile if one is missing.
    """

    profile, created = StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            "mobile": "Not provided",
            "student_class": 1,
        }
    )

    return profile


# ==================================
# HOME PAGE
# ==================================

def home(request):
    return render(request, "core/home.html")


# ==================================
# STUDENT REGISTRATION
# ==================================

def register(request):

    if request.method == "POST":

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = form.save()

                StudentProfile.objects.create(
                    user=user,
                    mobile=form.cleaned_data["mobile"],
                    student_class=int(
                        form.cleaned_data["student_class"]
                    ),
                )

            messages.success(
                request,
                "Registration successful. Please login."
            )

            return redirect("login")

    else:
        form = StudentRegistrationForm()

    return render(
        request,
        "core/register.html",
        {"form": form}
    )


# ==================================
# STUDENT LOGIN
# ==================================

def student_login(request):

    if request.method == "POST":

        form = StudentLoginForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect("dashboard")

    else:
        form = StudentLoginForm(request)

    return render(
        request,
        "core/login.html",
        {"form": form}
    )


# ==================================
# STUDENT DASHBOARD
# ==================================

@login_required
def dashboard(request):

    profile = get_student_profile(request.user)

    subjects = Subject.objects.filter(
        student_class=profile.student_class
    )

    materials = StudyMaterial.objects.filter(
        subject__student_class=profile.student_class
    ).select_related("subject").order_by("-created_at")

    quizzes = Quiz.objects.filter(
        subject__student_class=profile.student_class
    )

    attempts = list(
        QuizAttempt.objects.filter(
            student=request.user
        ).select_related("quiz").order_by("-attempted_at")
    )

    percentages = [
        (attempt.score / attempt.total_marks) * 100
        for attempt in attempts
        if attempt.total_marks > 0
    ]

    total_attempts = len(attempts)

    average_percentage = (
        round(sum(percentages) / len(percentages), 2)
        if percentages else 0
    )

    highest_percentage = (
        round(max(percentages), 2)
        if percentages else 0
    )

    # PERFORMANCE CHART DATA

    chart_attempts = list(reversed(attempts))

    chart_labels = [
        attempt.quiz.title
        for attempt in chart_attempts
    ]

    chart_percentages = [
        round(
            (attempt.score / attempt.total_marks) * 100, 2
        ) if attempt.total_marks > 0 else 0
        for attempt in chart_attempts
    ]

    return render(
        request,
        "core/dashboard.html",
        {
            "profile": profile,
            "subjects": subjects,
            "materials": materials,
            "quizzes": quizzes,
            "attempts": attempts,
            "total_attempts": total_attempts,
            "average_percentage": average_percentage,
            "highest_percentage": highest_percentage,
            "chart_labels": chart_labels,
            "chart_percentages": chart_percentages,
        }
    )


# ==================================
# STUDENT LOGOUT
# ==================================

@login_required
def student_logout(request):

    logout(request)

    return redirect("home")


# ==================================
# SUBJECT DETAILS
# ==================================

@login_required
def subject_detail(request, subject_id):

    profile = get_student_profile(request.user)

    subject = get_object_or_404(
        Subject,
        id=subject_id,
        student_class=profile.student_class
    )

    materials = StudyMaterial.objects.filter(
        subject=subject
    ).order_by("-created_at")

    quizzes = Quiz.objects.filter(
        subject=subject
    ).order_by("-created_at")

    return render(
        request,
        "core/subject_detail.html",
        {
            "subject": subject,
            "materials": materials,
            "quizzes": quizzes,
        }
    )


# ==================================
# ADMIN DASHBOARD
# ==================================

@staff_member_required
def admin_dashboard(request):

    context = {
        "total_students": StudentProfile.objects.count(),
        "total_subjects": Subject.objects.count(),
        "total_materials": StudyMaterial.objects.count(),
        "total_quizzes": Quiz.objects.count(),
        "total_questions": Question.objects.count(),
        "total_attempts": QuizAttempt.objects.count(),
    }

    return render(
        request,
        "core/admin_dashboard.html",
        context
    )


# ==================================
# STUDENT QUIZ LIST
# ==================================

@login_required
def quiz_list(request):

    profile = get_student_profile(request.user)

    quizzes = Quiz.objects.filter(
        subject__student_class=profile.student_class
    ).select_related("subject").order_by("-created_at")

    attempts = QuizAttempt.objects.filter(
        student=request.user
    )

    attempted_quiz_ids = attempts.values_list(
        "quiz_id",
        flat=True
    )

    return render(
        request,
        "core/quiz_list.html",
        {
            "quizzes": quizzes,
            "attempts": attempts,
            "attempted_quiz_ids": attempted_quiz_ids,
        }
    )


# ==================================
# QUIZ ATTEMPT
# ==================================

@login_required
def quiz_attempt(request, quiz_id):

    profile = get_student_profile(request.user)

    quiz = get_object_or_404(
        Quiz,
        id=quiz_id,
        subject__student_class=profile.student_class
    )

    previous_attempt = QuizAttempt.objects.filter(
        student=request.user,
        quiz=quiz
    ).first()

    if previous_attempt:

        return redirect(
            "quiz_result",
            attempt_id=previous_attempt.id
        )

    questions = Question.objects.filter(
        quiz=quiz
    ).order_by("id")

    if request.method == "POST":

        with transaction.atomic():

            previous_attempt = QuizAttempt.objects.filter(
                student=request.user,
                quiz=quiz
            ).first()

            if previous_attempt:

                return redirect(
                    "quiz_result",
                    attempt_id=previous_attempt.id
                )

            total_marks = sum(
                question.marks for question in questions
            )

            attempt = QuizAttempt.objects.create(
                student=request.user,
                quiz=quiz,
                score=0,
                total_marks=total_marks
            )

            score = 0

            for question in questions:

                selected_option = request.POST.get(
                    f"question_{question.id}"
                )

                if selected_option not in ["A", "B", "C", "D"]:
                    continue

                is_correct = (
                    selected_option == question.correct_option
                )

                if is_correct:
                    score += question.marks

                QuizAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_option=selected_option,
                    is_correct=is_correct
                )

            attempt.score = score

            attempt.save(update_fields=["score"])

        return redirect(
            "quiz_result",
            attempt_id=attempt.id
        )

    return render(
        request,
        "core/quiz_attempt.html",
        {
            "quiz": quiz,
            "questions": questions,
        }
    )


# ==================================
# QUIZ RESULT
# ==================================

@login_required
def quiz_result(request, attempt_id):

    attempt = get_object_or_404(
        QuizAttempt,
        id=attempt_id,
        student=request.user
    )

    answers = QuizAnswer.objects.filter(
        attempt=attempt
    ).select_related("question")

    answer_map = {
        answer.question_id: answer
        for answer in answers
    }

    questions = Question.objects.filter(
        quiz=attempt.quiz
    ).order_by("id")

    question_reviews = [
        {
            "question": question,
            "answer": answer_map.get(question.id),
        }
        for question in questions
    ]

    percentage = 0

    if attempt.total_marks > 0:

        percentage = round(
            (attempt.score / attempt.total_marks) * 100,
            2
        )

    return render(
        request,
        "core/quiz_result.html",
        {
            "attempt": attempt,
            "answers": answers,
            "questions": questions,
            "question_reviews": question_reviews,
            "percentage": percentage,
        }
    )


# ==================================
# STUDENT STUDY PLANNER
# ==================================

@login_required
def study_planner(request):

    profile = get_student_profile(request.user)

    subjects = Subject.objects.filter(
        student_class=profile.student_class
    )

    tasks = StudyTask.objects.filter(
        student=request.user
    ).select_related("subject").order_by(
        "study_date", "-created_at"
    )

    if request.method == "POST":

        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        study_date = request.POST.get("study_date")
        subject_id = request.POST.get("subject")

        if not title or not study_date or not subject_id:

            messages.error(
                request,
                "Please enter task title, subject and study date."
            )

        else:

            subject = get_object_or_404(
                Subject,
                id=subject_id,
                student_class=profile.student_class
            )

            StudyTask.objects.create(
                student=request.user,
                subject=subject,
                title=title,
                description=description,
                study_date=study_date
            )

            messages.success(
                request,
                "Study task added successfully!"
            )

            return redirect("study_planner")

    return render(
        request,
        "core/study_planner.html",
        {
            "subjects": subjects,
            "tasks": tasks,
        }
    )


# ==================================
# MARK TASK COMPLETED OR PENDING
# ==================================

@login_required
def toggle_study_task(request, task_id):

    if request.method == "POST":

        task = get_object_or_404(
            StudyTask,
            id=task_id,
            student=request.user
        )

        task.is_completed = not task.is_completed

        task.save(update_fields=["is_completed"])

    return redirect("study_planner")


# ==================================
# CLASS SUBJECTS
# ==================================

def class_subjects(request, class_num):

    subjects = Subject.objects.filter(
        student_class=class_num
    ).order_by("name")

    return render(
        request,
        "core/class_subjects.html",
        {
            "subjects": subjects,
            "class_num": class_num
        }
    )
