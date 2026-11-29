from django.db import models

from menu.models import Branch


class MissedRequest(models.Model):
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name="missed_requests",
        verbose_name="Филиал",
    )
    requested_dish = models.CharField("Запрошенное блюдо", max_length=150)
    raw_query = models.TextField("Исходный запрос гостя")
    created_at = models.DateTimeField("Время обращения", auto_now_add=True)

    class Meta:
        verbose_name = "Упущенный запрос"
        verbose_name_plural = "Упущенный спрос"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.requested_dish} ({self.branch.name})"
