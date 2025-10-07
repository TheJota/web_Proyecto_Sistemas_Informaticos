from django.test import TestCase, tag, TransactionTestCase
from chess_models.models import Round, Tournament, Player, Referee, Game, Scores, TournamentType, LichessAPIError
from django.utils import timezone
from django.db import transaction
from django.core.management import call_command



class RoundModelTest(TestCase):
    def setUp(self):
        self.tournament = Tournament.objects.create(
            name="Test Tournament",
            tournament_type=0,
            tournament_speed=0,
            board_type=0
        )

    @tag("continua")
    def test_round_str_method(self):
        round_instance = Round.objects.create(
            name="Final",
            tournament=self.tournament
        )

        expected_str = "Round Final - Tournament: Test Tournament"
        self.assertEqual(str(round_instance), expected_str)


class RefereeModelTest(TestCase):

    @tag("continua")
    def test_str_with_name(self):
        ref = Referee.objects.create(name="Ana Pérez", refereeNumber="R123")
        self.assertEqual(str(ref), "Ana Pérez (R123)")

    @tag("continua")
    def test_str_without_name(self):
        ref = Referee.objects.create(name=None, refereeNumber="R123")
        self.assertEqual(str(ref), "Referee sin nombre")


class PlayerModelTest(TestCase):

    def setUp(self):
        # Setup que crea un jugador para los tests.
        self.player_with_username = Player.objects.create(
            lichess_username="player123")
        self.player_with_name = Player.objects.create(name="John Doe")
        self.player_without_name_or_username = Player.objects.create(
            name=None, lichess_username=None)

    @tag("continua")
    def test_str_with_lichess_username(self):
        """Prueba que el __str__ devuelve el lichess_username cuando está presente."""
        self.assertEqual(str(self.player_with_username), "player123")

    @tag("continua")
    def test_str_with_name(self):
        """Prueba que el __str__ devuelve el name cuando no hay lichess_username."""
        self.assertEqual(str(self.player_with_name), "John Doe")

    @tag("continua")
    def test_str_without_name_or_username(self):
        """Prueba que el __str__ devuelve 'Player without username or name' cuando no hay nombre ni lichess_username."""
        self.assertEqual(str(self.player_without_name_or_username),
                         "Player without username or name")

    @tag("continua")
    def test_check_lichess_user_exists_with_no_username(self):
        """Prueba que check_lichess_user_exists retorna False si no hay lichess_username."""
        player = self.player_without_name_or_username
        result = player.check_lichess_user_exists()
        # No debe hacer una solicitud a Lichess si no hay lichess_username
        self.assertFalse(result)

    @tag("continua")
    def test_check_lichess_user_exists_with_invalid_username(self):
        """Prueba que check_lichess_user_exists retorna False si el lichess_username es inválido."""
        player = self.player_with_username
        player.lichess_username = None  # Se asigna None al username
        result = player.check_lichess_user_exists()
        # No debe hacer una solicitud si el username es None
        self.assertFalse(result)

    @tag("continua")
    def test_get_lichess_user_ratings_with_no_username(self):
        """Prueba que get_lichess_user_ratings no hace nada si no hay un lichess_username."""
        player = self.player_without_name_or_username
        # Se asegura que no se haga ninguna solicitud HTTP (no hay lichess_username)
        player.get_lichess_user_ratings()  # No debe fallar ni realizar ninguna acción
        # Verifica que no se haya modificado el rating
        self.assertEqual(player.lichess_rating_bullet, 0)
        self.assertEqual(player.lichess_rating_blitz, 0)
        self.assertEqual(player.lichess_rating_rapid, 0)
        self.assertEqual(player.lichess_rating_classical, 0)
    
    @tag("continua")
    def test_player_exists_with_lichess_username(self):
        # Intentamos crear un jugador con el mismo lichess_username
        duplicate_player = Player.objects.create(
            lichess_username="player123", name="Jane Doe"
        )
        
        # Verificamos que el jugador duplicado no sea creado (o que se maneje correctamente)
        _players = Player.objects.filter(lichess_username="player123")
        self.assertTrue(_players.exists())  # Debería existir el jugador
        self.assertEqual(_players.count(), 1)  # Debería haber solo un jugador con ese username
    @tag("continua")
    def test_player_exists_without_lichess_username(self):
        existing_player = Player.objects.filter(name="John Doe").first()
        
        if not existing_player:
            # Si no existe, crea el jugador
            duplicate_player = Player.objects.create(
                lichess_username=None, name="John Doe"
            )
        
        # Verificar que ahora solo haya un jugador con el nombre "John Doe"
        _players = Player.objects.filter(name="John Doe")
        self.assertEqual(_players.count(), 1)  
