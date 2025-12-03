from django.db import models
#from django.core.validators import RegexValidator
from rest_framework import serializers

class Panel(models.Model):
    key = models.CharField(max_length=10, blank=True, null=True)
    project = models.ForeignKey('project.project', on_delete=models.CASCADE, related_name="panels")
    material = models.CharField(max_length=255, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1, blank=True, null=True)
    depth = models.PositiveIntegerField(blank=True, null=True)
    width = models.PositiveIntegerField(blank=True, null=True)
    borders = models.JSONField(blank=True, null=True)
    edges = models.JSONField(blank=True, null=True)
    texture = models.BooleanField(blank=True, null=True)
    cuts = models.JSONField(blank=True, null=True)
    params = models.JSONField(default=dict, blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "panel"
        ordering = ["-id"]

    def __str__(self):
        return f"{self.depth}x{self.width} x{self.quantity}"
    

class PanelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Panel
        fields = '__all__'