from django.db import models, transaction
import requests
from requests.exceptions import HTTPError
from .constants import Scores, TournamentType
from .player import Player, LichessAPIError
from .round import Round
from django.utils import timezone



class Game(models.Model):
    white = models.ForeignKey(
        'Player',
        on_delete=models.CASCADE,
        related_name='games_as_white',
        verbose_name="Player with white pieces",
        null=True, 
        blank=True,  
    )

    black = models.ForeignKey(
        'Player',
        on_delete=models.CASCADE,
        related_name='games_as_black',
        verbose_name="Player with black pieces",
        null=True,  
        blank=True, 
    )

    finished = models.BooleanField(
        verbose_name="Game finished",
        default=False,  
    )

    round = models.ForeignKey(
        'Round',
        on_delete=models.CASCADE,
        verbose_name="Round",
        null=False,  
        blank=False,  
    )

    start_date = models.DateTimeField(
        verbose_name="Start date",
        auto_now_add=True,  
    )

    update_date = models.DateTimeField(
        verbose_name="Update date",
        auto_now=True,  # Se actualiza automáticamente al modificar
    )

    result = models.CharField(
        verbose_name="Result",
        max_length=1,
        choices=Scores.choices,
        default=Scores.NOAVAILABLE,  
    )

    ranking_order = models.IntegerField(
        verbose_name="Ranking order",
        default=0,  # Valor por defecto
        null=True,  # Puede ser nulo
        blank=True,  # Puede estar vacío en formularios
    )

    def __str__(self):
        return f"{self.white}({self.white.id}) vs {self.black}({self.black.id}) = {self.result.label}"

    def get_lichess_game_result(self, game_id):

        # Make the API request to Lichess
        url = f"https://lichess.org/api/game/{game_id}"
        headers = {"Accept": "application/json"}

        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status() 
            game_data = response.json()

            white_player = game_data['players']['white']['userId'].lower()
            black_player = game_data['players']['black']['userId'].lower()

            if (white_player != self.white.lichess_username.lower() or black_player != self.black.lichess_username.lower()):
                raise LichessAPIError(f"Players for game {game_id} are different")

            winner = game_data.get('winner')
            status = game_data.get('status')

            if winner == 'white':
                result = Scores.WHITE
            elif winner == 'black':
                result = Scores.BLACK
            elif status == 'draw':
                result = Scores.DRAW
            else:
                result = None
            
            if result is None:
                result = Scores.DRAW 

            return result, white_player, black_player
        except requests.exceptions.RequestException as e:
            # Handle API request errors
            raise LichessAPIError("Failed to fetch data for game")
        except (KeyError, ValueError) as e:
            # Handle parsing errors
            raise LichessAPIError(
                f"Error parsing Lichess API response: {str(e)}")

    class Meta:
        verbose_name = "Game"
        verbose_name_plural = "Games"


def create_rounds(tournament, swissByes=[]):
    if tournament.tournament_type != TournamentType.ROUNDROBIN:
        return

    players = list(tournament.players.all().order_by('id'))
    n = len(players)

    if n % 2 != 0:
        return

    num_rounds = n - 1
    num_boards = n // 2

    with transaction.atomic():
        rounds = [
            Round.objects.create(
                tournament=tournament,
                name=f"Ronda {i+1}",
                start_date=timezone.now()
            ) for i in range(num_rounds)
        ]

        pairing = {
            b: {'white': b - 1, 'black': n - b}
            for b in range(1, num_boards + 1)
        }

        for board, match in pairing.items():
            Game.objects.create(
                white=players[match['white']],
                black=players[match['black']],
                round=rounds[0]
            )

        nplayer_white = False
        for rnd in range(1, num_rounds): 
            playerlist = [
                pairing[b][c]
                for b in range(1, num_boards + 1)
                for c in ('white', 'black')
                if pairing[b][c] < n - 1
            ]

            pairing = {}
            last = playerlist.pop()
            if nplayer_white:
                pairing[1] = {'white': last, 'black': n - 1}
            else:
                pairing[1] = {'white': n - 1, 'black': last}

            Game.objects.create(
                white=players[pairing[1]['white']],
                black=players[pairing[1]['black']],
                round=rounds[rnd]
            )

            for board in range(2, num_boards + 1):
                black = playerlist.pop()
                white = playerlist.pop()
                pairing[board] = {'white': white, 'black': black}
                Game.objects.create(
                    white=players[white],
                    black=players[black],
                    round=rounds[rnd]
                )

            nplayer_white = not nplayer_white
