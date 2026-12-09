from django.contrib import admin
from .models import (
    StudentProfile,
    Subject,
    StudyMaterial,
    Quiz,
    Question,
    QuizAttempt,
    QuizAnswer
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile', 'student_class', 'created_at')
    search_fields = ('user__username', 'mobile')
    list_filter = ('student_class',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'student_class', 'created_at')
    search_fields = ('name',)
    list_filter = ('student_class',)


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'created_at')
    search_fields = ('title',)
    list_filter = ('subject',)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'created_at')
    search_fields = ('title',)
    list_filter = ('subject',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'quiz', 'correct_option', 'marks')
    search_fields = ('question_text',)
    list_filter = ('quiz',)


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'score', 'total_marks', 'attempted_at')
    search_fields = ('student__username', 'quiz__title')
    list_filter = ('quiz',)


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_option', 'is_correct')
    list_filter = ('selected_option', 'is_correct')