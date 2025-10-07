from django.contrib import admin

from .models import Tournament, Player, Referee, Round, Game, TournamentPlayer

admin.site.register(Tournament)
admin.site.register(Player)
admin.site.register(Referee)
admin.site.register(Round)
admin.site.register(Game)
admin.site.register(TournamentPlayer)
