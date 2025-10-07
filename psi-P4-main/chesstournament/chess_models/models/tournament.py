from django.db import models
from django.contrib.auth.models import User
from .player import Player
from .referee import Referee
from .game import Game
from .constants import TournamentType, TournamentSpeed, TournamentBoardType, RankingSystem, Scores


class RankingSystemClass (models.Model):
    value = models.CharField(
        max_length=2,
        choices=RankingSystem.choices,
        primary_key=True
    )


class Tournament(models.Model):
    name = models.CharField(max_length=128, unique=True)

    administrativeUser = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True)

    players = models.ManyToManyField(
        Player, blank=True, through='TournamentPlayer')

    referee = models.ForeignKey(
        Referee, on_delete=models.SET_NULL, null=True, blank=True)

    start_date = models.DateField(auto_now_add=True)

    end_date = models.DateField(null=True, blank=True)

    max_update_time = models.IntegerField(default=43200)

    only_administrative = models.BooleanField(default=False)

    tournament_type = models.CharField(
        max_length=2, choices=TournamentType.choices)

    tournament_speed = models.CharField(
        max_length=2, choices=TournamentSpeed.choices)

    board_type = models.CharField(
        max_length=3, choices=TournamentBoardType.choices)

    win_points = models.FloatField(default=1.0)

    draw_points = models.FloatField(default=0.5)

    lose_points = models.FloatField(default=0.0)

    timeControl = models.CharField(max_length=32, default='15+0')

    number_of_rounds_for_swiss = models.IntegerField(default=0)

    rankingList = models.ManyToManyField(
        RankingSystemClass, blank=True, through='TournamentRankingSystem')

    def getPlayers(self, sorted=False):
        """ Devuelve los jugadores del torneo, opcionalmente ordenados. """
        players_list = list(self.players.order_by("id"))

        if not sorted:
            return players_list

        # Sort by appropriate rating based on tournament speed and board type
        if self.tournament_speed == TournamentSpeed.RAPID and self.board_type == TournamentBoardType.LICHESS:
            return sorted(players_list, key=lambda p: p.lichess_rating_rapid if p.lichess_rating_rapid else 0, reverse=True)
        elif self.tournament_speed == TournamentSpeed.BLITZ and self.board_type == TournamentBoardType.LICHESS:
            return sorted(players_list, key=lambda p: p.lichess_rating_blitz if p.lichess_rating_blitz else 0, reverse=True)
        elif self.tournament_speed == TournamentSpeed.CLASSICAL and self.board_type == TournamentBoardType.OTB:
            return sorted(players_list, key=lambda p: p.fide_rating_classical if p.fide_rating_classical else 0, reverse=True)

        # Default sorting by name if no specific rating applies
        return sorted(players_list, key=lambda p: p.name if p.name else "")

    def getPlayersCount(self):
        """ Devuelve el número de jugadores registrados en el torneo. """
        return self.players.count()

    def __str__(self):
        return self.name

    def cleanRankingList(self):
        """ Limpia el campo ranking list del torneo. """
        self.rankingList.clear()
        self.save()

    def addToRankingList(self, ranking_system_value):
        """ Añade un objeto de clase RankingSystem al campo rankingList. """
        valid_values = [choice[0] for choice in RankingSystem.choices]
        if ranking_system_value not in valid_values:
            raise ValueError(
                f"Valor '{ranking_system_value}' no es un sistema de ranking válido")

        # Obtener o crear el objeto RankingSystemClass
        ranking_system, created = RankingSystemClass.objects.get_or_create(
            value=ranking_system_value
        )

        # Añadir al rankingList
        self.rankingList.add(ranking_system)
        self.save()

    def removeFromRankingList(self, ranking_system_value):
        """ 
        Elimina un objeto de clase RankingSystem del campo rankingList.

        Args:
            ranking_system_value: Valor del sistema de ranking a eliminar
        """
        valid_values = [choice[0] for choice in RankingSystem.choices]
        if ranking_system_value not in valid_values:
            raise ValueError(
                f"Valor '{ranking_system_value}' no es un sistema de ranking válido")

        try:
            # Obtener el objeto RankingSystemClass
            ranking_system = RankingSystemClass.objects.get(
                value=ranking_system_value)

            # Eliminar del rankingList si existe
            if ranking_system in self.rankingList.all():
                self.rankingList.remove(ranking_system)
                self.save()

        except RankingSystemClass.DoesNotExist:
            # No hacer nada si no existe
            pass

    def getRoundCount(self):
        return self.round_set.count()
    
    def getGames(self):
        """Devuelve todos los juegos asociados al torneo."""
        return Game.objects.filter(round__tournament=self)

    def get_number_of_rounds_with_games(self):
        from .round import Round
        return Round.objects.filter(
            tournament=self,
            id__in=Game.objects.filter(finished=True).values('round')
        ).distinct().count()

    def get_latest_round_with_games(self):
        from .round import Round
        try:
            latest_round = self.round_set.filter(  # Usamos round_set en lugar de 'rounds'
                game__finished=True
            ).latest('start_date')
            return latest_round  # O latest_round.id si prefieres
        except Round.DoesNotExist:
            return None

def getScores(tournament):
    """
    Devuelve un diccionario con las puntuaciones de cada jugador en el torneo.
    La clave principal es el jugador, y cada valor es otro diccionario que contiene
    al menos la clave RankingSystem.PLAIN_SCORE.value con la puntuación del jugador.
    """
    from .constants import RankingSystem, Scores
    from .game import Game

    PLAIN_SCORE = RankingSystem.PLAIN_SCORE.value
    results = {}

    # initialize the points for the players
    players = tournament.getPlayers()
    for player in players:
        results[player] = {}
        results[player][PLAIN_SCORE] = 0

    # update PLAIN_SCORE with the player points
    games = Game.objects.filter(
        round__tournament=tournament,
        finished=True
    )

    for game in games:
        if game.result == Scores.WHITE:
            results[game.white][PLAIN_SCORE] += tournament.win_points
            results[game.black][PLAIN_SCORE] += tournament.lose_points
        elif game.result == Scores.BLACK:
            results[game.white][PLAIN_SCORE] += tournament.lose_points
            results[game.black][PLAIN_SCORE] += tournament.win_points
        elif game.result == Scores.DRAW:
            results[game.white][PLAIN_SCORE] += tournament.draw_points
            results[game.black][PLAIN_SCORE] += tournament.draw_points
        elif game.result == Scores.FORFEITWIN:
            results[game.white][PLAIN_SCORE] += tournament.win_points

        elif game.result == Scores.FORFEITLOSS:
            if game.black in results:
                results[game.black][PLAIN_SCORE] += tournament.win_points

        elif game.result == Scores.BYE_H:
            results[game.white][PLAIN_SCORE] += tournament.draw_points

        elif game.result == Scores.BYE_F:
            results[game.white][PLAIN_SCORE] += tournament.win_points

        elif game.result == Scores.BYE_U:
            results[game.white][PLAIN_SCORE] += tournament.win_points

        elif game.result in (Scores.BYE_Z, Scores.NOAVAILABLE):
            pass
    return results


def getBlackWins(tournament, results):

    # initialize WINS and BLACKTIMES
    WINS = RankingSystem.WINS.value
    BLACKTIMES = RankingSystem.BLACKTIMES.value

    # Inicializar los contadores
    players = tournament.getPlayers()
    for player in players:
        results[player][WINS] = 0
        results[player][BLACKTIMES] = 0

    # Obtener todas las partidas terminadas del torneo donde ambos jugadores estuvieron presentes
    games = Game.objects.filter(
        round__tournament=tournament,
        finished=True,
        white__isnull=False,
        black__isnull=False
    ).exclude(
        result__in=[Scores.FORFEITWIN, Scores.FORFEITLOSS, Scores.BYE_U,
                    Scores.BYE_F, Scores.BYE_Z, Scores.BYE_H]  # Excluir partidas no válidas
    )

    # update WINS and BLACKTIMES with the player points
    for game in games:
        # Contar veces jugando con negras
        results[game.black][BLACKTIMES] += 1

        # Contar victorias
        if game.result == Scores.WHITE:
            results[game.white][WINS] += 1
        elif game.result == Scores.BLACK:
            results[game.black][WINS] += 1

    return results


class TournamentPlayer(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.player} in {self.tournament}"


class TournamentRankingSystem(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    ranking_system = models.ForeignKey(RankingSystemClass, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        unique_together = ('tournament', 'ranking_system')

    def __str__(self):
        return f"{self.ranking_system.get_value_display()} in {self.tournament}"


def getRanking(tournament):

    from .constants import RankingSystem
    from .game import Game
    from .tournament import getScores, getBlackWins

    try:
        results = getScores(tournament)
    except Exception as e:
        return {"error": f"Error al obtener las puntuaciones: {str(e)}"}

    # Añadir victorias y veces jugando con negras
    try:
        results = getBlackWins(tournament, results)
    except Exception as e:
        return {"error": f"Error al obtener las victorias y negras: {str(e)}"}


    # Comprobar si se han jugado partidas
    games_played = Game.objects.filter(
        round__tournament=tournament,
        finished=True
    ).exists()

    # Si no se han jugado partidas, devolver los jugadores en orden original
    if not games_played:
        players = tournament.getPlayers()
        ranked_results = {}
        for i, player in enumerate(players):
            ranked_results[player] = {
                'rank': i + 1,
                RankingSystem.PLAIN_SCORE.value: 0,
                RankingSystem.WINS.value: 0,
                RankingSystem.BLACKTIMES.value: 0
            }
        return ranked_results

    # Preparar los criterios de ordenación según el rankingList del torneo
    # Siempre ordenar primero por puntuación
    ranking_criteria = [RankingSystem.PLAIN_SCORE.value]

    # Añadir criterios adicionales si están en rankingList
    try:
        ranking_systems = tournament.rankingList.all()
    except Exception as e:
        return {"error": f"Error al obtener el sistema de ranking del torneo: {str(e)}"}

    for system in ranking_systems:
        if system.value != RankingSystem.PLAIN_SCORE.value and system.value in [RankingSystem.WINS.value, RankingSystem.BLACKTIMES.value]:
            ranking_criteria.append(system.value)

    # Ordenar los jugadores según los criterios
    sorted_players = sorted(
        results.keys(),
        key=lambda player: tuple(results[player].get(
            criterion, 0) for criterion in ranking_criteria),
        reverse=True  # Orden descendente (mayor puntuación primero)
    )

    # Crear el diccionario final con el formato requerido
    ranked_results = {}
    for i, player in enumerate(sorted_players):
        ranked_results[player] = {
            'rank': i + 1,
            RankingSystem.PLAIN_SCORE.value: results[player][RankingSystem.PLAIN_SCORE.value],
            RankingSystem.WINS.value: results[player][RankingSystem.WINS.value],
            RankingSystem.BLACKTIMES.value: results[player][RankingSystem.BLACKTIMES.value]
        }

    return ranked_results
