from django.db import models


class Project(models.Model):
    CHOICES = [
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('optimized', 'Optimized'),
    ]
    name = models.CharField(max_length=255, blank=True, null=True)
    profile = models.IntegerField(blank=True, null=True)

    status = models.CharField(max_length=50, choices=CHOICES, default='draft')
    boards = models.JSONField(default=list, blank=True, null=True)
    edges = models.JSONField(default=list, blank=True, null=True)

    signature = models.ImageField(upload_to='signatures/', blank=True, null=True)
    observation = models.TextField(blank=True)
    conformity = models.BooleanField(default=False)
    photos = models.JSONField(default=list, blank=True, null=True)

    optimization = models.CharField(max_length=100, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "project"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.created_at})"