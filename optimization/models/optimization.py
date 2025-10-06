from django.db import models
from django.utils import timezone

OPTIMIZER_CHOICES = [
    ("haixun", "Haixun"),
    ("lepton", "LeptonOptimizer"),
    ("other", "Other"),
]

STATUS_CHOICES = [
    ("pending", "pending"),
    ("preparing", "preparing"),
    ("running", "running"),
    ("completed", "completed"),
    ("failed", "failed"),
]

class Optimization(models.Model):
    project = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=1000, null=True, blank=True)
    customer = models.CharField(max_length=100, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    # cual optimizador lo ejecuto
    optimizer = models.CharField(max_length=50, choices=OPTIMIZER_CHOICES, default="other")

    # resultado y rutas de archivos generados por el proceso (lista de strings: paths o urls)
    success = models.BooleanField(null=True)  # True/False/None (si no se ha terminado)
    files = models.JSONField(blank=True, null=True, default=list)   # ej: ["/path/out1.json","/path/layout.svg"]

    # parametros de entrada y metricas de salida (flexible)
    params = models.JSONField(blank=True, null=True, default=dict)
    metrics = models.JSONField(blank=True, null=True, default=dict)

    # ruta a log (string)
    log = models.CharField(max_length=1024, blank=True)

    notes = models.TextField(blank=True)

    order = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = "optimization"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Optimization {self.id}"

    @property
    def duration_seconds(self):
        if self.started_at and self.finished_at:
            return int((self.finished_at - self.started_at).total_seconds())
        return None

    def mark_preparing(self):
        self.started_at = timezone.now()
        self.status = "preparing"
        self.save(update_fields=["started_at", "status"])

    def mark_started(self):
        self.started_at = timezone.now()
        self.status = "running"
        self.save(update_fields=["started_at", "status"])

    def mark_finished(self, success=True, files=None, metrics=None, order=None):
        self.finished_at = timezone.now()
        self.success = bool(success)
        self.status = "completed" if success else "failed"
        if self.files is None:
            self.files = []
        self.files.extend(files if isinstance(files, list) else [files])
        if metrics is not None:
            self.metrics = metrics
        if order is not None:
            self.order = order
        self.save()

    def mark_failed(self, notes=None):
        self.finished_at = timezone.now()
        self.success = False
        self.status = "failed"
        if notes:
            self.notes = notes
        self.save()