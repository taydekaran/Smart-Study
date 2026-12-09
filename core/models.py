
from django.db import models
from django.contrib.auth.models import User


# ==================================
# STUDENT PROFILE MODEL
# ==================================

class StudentProfile(models.Model):

    CLASS_CHOICES = [
        (i, f"Class {i}") for i in range(1, 13)
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )

    mobile = models.CharField(max_length=15)

    student_class = models.PositiveSmallIntegerField(
        choices=CLASS_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# ==================================
# SUBJECT MODEL
# ==================================

class Subject(models.Model):

    CLASS_CHOICES = [
        (i, f"Class {i}") for i in range(1, 13)
    ]

    name = models.CharField(max_length=100)

    student_class = models.PositiveSmallIntegerField(
        choices=CLASS_CHOICES
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('name', 'student_class')
        ordering = ['student_class', 'name']

    def __str__(self):
        return f"{self.name} - Class {self.student_class}"


# ==================================
# STUDY MATERIAL MODEL
# ==================================

class StudyMaterial(models.Model):

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="materials"
    )

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    file = models.FileField(
        upload_to="study_materials/"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==================================
# QUIZ MODEL
# ==================================

class Quiz(models.Model):

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="quizzes"
    )

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==================================
# QUESTION MODEL
# ==================================

class Question(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()

    option_a = models.CharField(max_length=255)

    option_b = models.CharField(max_length=255)

    option_c = models.CharField(max_length=255)

    option_d = models.CharField(max_length=255)

    correct_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    marks = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.question_text


# ==================================
# QUIZ ATTEMPT MODEL
# ==================================

class QuizAttempt(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="quiz_attempts"
    )

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="attempts"
    )

    score = models.PositiveIntegerField(default=0)

    total_marks = models.PositiveIntegerField(default=0)

    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title}"


# ==================================
# QUIZ ANSWER MODEL
# ==================================

class QuizAnswer(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE
    )

    selected_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ('attempt', 'question')

    def __str__(self):
        return f"{self.attempt.student.username} - Question {self.question.id}"


# STUDENT STUDY PLANNER
class StudyTask(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="study_tasks"
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="study_tasks"
    )

    title = models.CharField(max_length=200)

    description = models.TextField(
        blank=True,
        null=True
    )

    study_date = models.DateField()

    is_completed = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title
