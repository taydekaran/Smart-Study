
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Registration
    path('register/', views.register, name='register'),

    # Login
    path('login/', views.student_login, name='login'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Logout
    path('logout/', views.student_logout, name='logout'),

    # Subjects
    path(
        'subject/<int:subject_id>/',
        views.subject_detail,
        name='subject_detail'
    ),

    # Admin Dashboard
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # Quizzes
    path('quizzes/', views.quiz_list, name='quiz_list'),

    path(
        'quiz/<int:quiz_id>/attempt/',
        views.quiz_attempt,
        name='quiz_attempt'
    ),

    path(
        'quiz/result/<int:attempt_id>/',
        views.quiz_result,
        name='quiz_result'
    ),

    # Study Planner
    path(
        'study-planner/',
        views.study_planner,
        name='study_planner'
    ),

    # Complete Study Task
    path(
        'study-task/<int:task_id>/toggle/',
        views.toggle_study_task,
        name='toggle_study_task'
    ),
path(
    'class/<int:class_num>/',
    views.class_subjects,
    name='class_subjects'
),
]