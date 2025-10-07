from django.db import models
from django.utils.timezone import now

class Round(models.Model):

    name = models.CharField(max_length=128, blank=False, null=False)
    tournament = models.ForeignKey(
        'Tournament', on_delete=models.CASCADE)
    start_date = models.DateTimeField(default=now, null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    finish = models.BooleanField(default=False)

    def __str__(self):
        return f"Round {self.name} - Tournament: {self.tournament.name}"