from django.db import models
from django.core.exceptions import ValidationError


class Config(models.Model):
    """Configuración única para el agrupamiento de piezas pequeñas"""

    name = models.CharField(max_length=100, unique=True, default="default", help_text="Nombre de la configuración")

    enabled = models.BooleanField(
        default=True, help_text="Indica si esta configuración está habilitada"
    )

    default = models.BooleanField(
        default=True, help_text="Indica si esta es la configuración por defecto"
    )

    drill_diameter = models.IntegerField(
        default=6, help_text="Diámetro de la broca en mm"
    )

    saw_width = models.IntegerField(
        default=4, help_text="Ancho de corte de la sierra en mm"
    )
    small_dimension_threshold = models.IntegerField(
        default=100,
        help_text="Umbral para considerar dimensión pequeña (depth o width en mm)",
    )
    perimeter_threshold = models.IntegerField(
        default=600, help_text="Umbral de perímetro para agrupar en mm"
    )
    max_grouping_length = models.IntegerField(
        default=450,
        help_text="Longitud máxima para agrupar piezas pequeñas en mm",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuración de Agrupamiento de Tableros"
        verbose_name_plural = "Configuración de Agrupamiento de Tableros"

    def save(self, *args, **kwargs):
        """Si se asigna default=True, todos los demás registros se ponen en False"""
        if self.default:
            Config.objects.exclude(pk=self.pk).update(default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return "Configuración de Agrupamiento de Tableros"
