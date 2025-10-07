from django.db import models


class Referee(models.Model):

    name = models.CharField(
        max_length=128, 
        blank=True, 
        null=True
    )

    refereeNumber = models.CharField(
        max_length=32, 
        default='-1', 
        blank=True, 
        null=True
    )

    class Meta:
        verbose_name = "Referee"
        verbose_name_plural = "Referees"

    def __str__(self):
        if self.name:
            return f"{self.name} ({self.refereeNumber})"
        return "Referee sin nombre"
