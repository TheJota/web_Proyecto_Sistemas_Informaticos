from django.shortcuts import render

# api/views.py
from rest_framework import viewsets, permissions, status
from chess_models.models import Player, Referee, Game, Tournament, Round
from chess_models.models.tournament import getRanking
from chess_models.models.game import create_rounds

from rest_framework.pagination import PageNumberPagination
from api.serializers import (
    PlayerSerializer,
    RefereeSerializer,
    GameSerializer,
    TournamentSerializer,
    RoundSerializer
)
from djoser.views import UserViewSet
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.exceptions import ObjectDoesNotExist
from chess_models.models.player import LichessAPIError
from chess_models.models.constants import Scores, TournamentType, RankingSystem
import requests


import re
from chess_models.models.tournament import TournamentBoardType


class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


class PlayerViewSet(viewsets.ModelViewSet):
    queryset = Player.objects.all()
    serializer_class = PlayerSerializer


class RefereeViewSet(viewsets.ModelViewSet):
    queryset = Referee.objects.all()
    serializer_class = RefereeSerializer


class GameViewSet(viewsets.ModelViewSet):
    queryset = Game.objects.all()
    serializer_class = GameSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update']:
            return []
        return [permissions.IsAuthenticated()]

    def update(self, request, *args, **kwargs):
        instance = self.get_object()

        if instance.finished:
            if not request.user.is_authenticated or request.user != instance.round.tournament.administrativeUser:
                # Solo el administrador puede actualizar un juego finalizado
                return Response(
                    {"result": False, "message": "Este juego ya ha sido finalizado."},
                    status=status.HTTP_403_FORBIDDEN
                )

        response = super().update(request, *args, **kwargs)

        if not instance.finished:
            instance.refresh_from_db()
            instance.finished = True
            instance.save()

        return response


class TournamentViewSet(viewsets.ModelViewSet):
    queryset = Tournament.objects.all().order_by('-start_date', '-id')
    serializer_class = TournamentSerializer
    pagination_class = CustomPagination

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return []
        return [permissions.IsAuthenticated()]


class RoundViewSet(viewsets.ModelViewSet):
    queryset = Round.objects.all()
    serializer_class = RoundSerializer


class CustomUserViewSet(UserViewSet):
    def create(self, request, *args, **kwargs):
        return Response(
            {
                "result": False,
                "message": "No está permitido crear usuarios desde la API."
            },
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )


class CreateRoundAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):

        try:
            tournament_id = int(request.data.get('tournament_id'))
        except (TypeError, ValueError):
            return Response({
                "result": False,
                "message": "Invalid or missing tournament_id"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Get swissByes parameter (optional)
        swissByes = request.data.get('swissByes', [])

        # Buscar el torneo
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except ObjectDoesNotExist:
            return Response({
                "result": False,
                "message": "Tournament not found"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Comprobar si hay jugadores
        if tournament.getPlayersCount() == 0:
            return Response({
                "result": False,
                "message": "No players registered in this tournament"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Llamar a la función que crea las rondas
        try:
            create_rounds(tournament, swissByes)
        except Exception as e:
            return Response({
                "result": False,
                "message": f"Error creating round: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Si todo fue bien
        return Response({
            "result": True,
            "message": "Round created successfully"
        }, status=status.HTTP_201_CREATED)


class SearchTournamentsAPIView(APIView):
    permission_classes = []

    def post(self, request):
        search_string = request.data.get('search_string', '')

        if not search_string:
            return Response({
                "result": False,
                "message": "search_string is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        tournaments = Tournament.objects.filter(name__icontains=search_string)

        # Ordenar los resultados por nombre (descendente)
        tournaments = tournaments.order_by('-name')

        serializer = TournamentSerializer(tournaments, many=True)

        return Response(
            serializer.data, status=status.HTTP_200_OK)


class TournamentCreateAPIView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def check_lichess_user_exists(self, lichess_username):
        """Comprueba si el usuario existe en Lichess."""
        if not lichess_username:
            return False

        url = f"https://lichess.org/api/user/{lichess_username}"
        response = requests.get(url)
        return response.status_code == 200

    def post(self, request):
        try:
            data = request.data
            name = data.get("name")
            if Tournament.objects.filter(name=name).exists():
                return Response({
                    "result": False,
                    "message": "A tournament with this name already exists."
                }, status=status.HTTP_400_BAD_REQUEST)

            # Crear el torneo
            tournament = Tournament.objects.create(
                name=name,
                administrativeUser=request.user,
                only_administrative=data.get("only_administrative", False),
                tournament_type=data.get("tournament_type"),
                board_type=data.get("board_type"),
                win_points=float(data.get("win_points", 1.0)),
                draw_points=float(data.get("draw_points", 0.5)),
                lose_points=float(data.get("lose_points", 0.0)),
                tournament_speed=data.get("tournament_speed")
            )

            # Añadir rankingList
            ranking_methods = data.get("ranking_methods", [])
            tournament.rankingList.set(ranking_methods)

            # Procesar jugadores
            players_data = data.get("players", [])

            if isinstance(players_data, str):
                lines = [line.strip() for line in players_data.strip().split(
                    '\n') if line.strip()]
                if not lines:
                    players_data = []
                else:
                    header = [h.strip().lower() for h in lines[0].split(',')]
                    rows = lines[1:] if any(h in header for h in [
                                            "lichess_username", "name", "email"]) else lines

                    players_data = []
                    for row in rows:
                        parts = [p.strip() for p in row.split(',')]
                        if header == ["lichess_username"] and len(parts) == 1:
                            players_data.append({"lichess_username": parts[0]})
                        elif header == ["name", "email"] and len(parts) == 2:
                            players_data.append(
                                {"name": parts[0], "email": parts[1]})
                        elif len(parts) == 1 and board_type == "LICHESS":
                            players_data.append({"lichess_username": parts[0]})

            players_list = []
            board_type = tournament.board_type

            
            for player_data in players_data:
                if board_type.upper() == "OTB":
                    player, _ = Player.objects.get_or_create(
                        defaults={"name": player_data["name"]},
                        email=player_data["email"],
                    )

                elif board_type.upper() == "LIC" or board_type == TournamentBoardType.LICHESS:
                    lichess_username = player_data.get("lichess_username")
                    # Check if Lichess username exists
                    if lichess_username and not self.check_lichess_user_exists(lichess_username):
                        return Response({
                            "result": False,
                            "message": f"Error: can not add players to tournament"
                        }, status=status.HTTP_400_BAD_REQUEST)

                    player, _ = Player.objects.get_or_create(
                        defaults={
                            "lichess_username": lichess_username},
                    )

                players_list.append(player)

            tournament.players.set(players_list)

            try:
                create_rounds(tournament)
            except Exception as e:
                return Response({
                    "result": False,
                    "message": f"Error creating rounds: {str(e)}"
                }, status=status.HTTP_400_BAD_REQUEST)

            tournament.save()
            if "players" in data:
                del data["players"]
            serializer = TournamentSerializer(tournament)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            print(f"Error creating tournament: {str(e)}")
            return Response({
                "result": False,
                "message": f"Error creating tournament: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)


class GetRanking(APIView):
    permission_classes = []

    def get(self, request, tournament_id):
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response({
                "result": False,
                "message": f"Error: Tournament with id {tournament_id} not found."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            ranking_data = getRanking(tournament)
            if not isinstance(ranking_data, dict):
                return Response({
                    "result": False,
                    "message": "Error: The ranking data format is invalid."
                }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                "result": False,
                "message": f"Error generating ranking: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)

        results = {}

        for i, (player, data) in enumerate(ranking_data.items()):
            if not isinstance(data, dict):
                continue

            entry = {
                "id": player.id,
                "name": player.lichess_username if player.lichess_username else player.name,
                "score": data.get(RankingSystem.PLAIN_SCORE.value, 0),
                "rank": data.get("rank", None)
            }

            # Añadir métricas adicionales si existen
            if RankingSystem.WINS.value in data:
                entry["WI"] = data[RankingSystem.WINS.value]
            if RankingSystem.BLACKTIMES.value in data:
                entry["BT"] = data[RankingSystem.BLACKTIMES.value]

            results[str(i)] = entry

        return Response(results, status=status.HTTP_200_OK)


class GetPlayers(APIView):
    def get(self, request, tournament_id):
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response({
                "result": False,
                "message": f"Tournament with id {tournament_id} not found."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Obtén el parámetro 'sorted' de los parámetros de la solicitud (por ejemplo, ?sorted=true)
        sorted_players = request.query_params.get(
            'sorted', 'false').lower() == 'true'

        # Obtener la lista de jugadores, ordenada según el parámetro 'sorted'
        players = tournament.getPlayers(sorted=sorted_players)

        # Serializar los jugadores
        player_serializer = PlayerSerializer(players, many=True)

        return Response(player_serializer.data, status=status.HTTP_200_OK)


class GetRoundResults(APIView):
    permission_classes = []  # Acceso público

    def get(self, request, tournament_id):
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response({
                "result": False,
                "message": f"Tournament with id {tournament_id} not found."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Obtener todas las rondas del torneo, ordenadas por ID
        rounds = Round.objects.filter(
            tournament=tournament).order_by('id')

        results = {}

        for rnd in rounds:
            games = Game.objects.filter(
                round=rnd).order_by('-ranking_order')

            game_rounds = {}

            for game in games:
                white_name = (game.white.lichess_username if game.white and game.white.lichess_username else game.white.name if game.white else None)

                black_name = (game.black.lichess_username if game.black and game.black.lichess_username else game.black.name if game.black else None)


                data_game = {
                    "id": game.id,
                    "white": game.white.id if game.white else None,
                    "black": game.black.id if game.black else None,
                    "white_name": white_name,
                    "black_name": black_name,
                    "result": game.result,
                    "ranking_order": game.ranking_order,
                }
                game_rounds[str(game.id)] = data_game
            rounds_data = {
                "round_id": rnd.id,
                "round_name": rnd.name,
                "games": game_rounds

            }
            results[str(rnd.id)] = rounds_data

        return Response(
            results,
            status=status.HTTP_200_OK)


class UpdateLichessGameAPIView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        game_id = request.data.get('game_id')
        lichess_game_id = request.data.get('lichess_game_id')

        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response({
                "result": False,
                "message": "Game does not exist"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Si está finalizado, solo el admin puede modificarlo
        if game.finished is True:
            if not request.user.is_authenticated or not request.user.is_staff:
                return Response({
                    "result": False,
                    "message": "Game is blocked, only administrator can update it"
                }, status=status.HTTP_403_FORBIDDEN)

        # Conectamos a Lichess y obtenemos el resultado
        try:
            winner, white, black = game.get_lichess_game_result(
                lichess_game_id)
        except LichessAPIError as e:
            return Response({
                "result": False,
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

        # Guardamos el resultado
        game.result = winner
        game.finished = True
        game.save()

        return Response({"result": True}, status=status.HTTP_200_OK)


class UpdateOTBGameAPIView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        game_id = request.data.get('game_id')
        otb_result = request.data.get('otb_result', '').lower()
        email = request.data.get('email')

        # Validar el juego
        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response({
                "result": False,
                "message": "Game does not exist"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Si ya está finalizado, solo un admin puede modificarlo
        if game.finished:
            if not request.user.is_authenticated or not request.user.is_staff:
                return Response({
                    "result": False,
                    "message": "Game is blocked, only administrator can update it"
                }, status=status.HTTP_403_FORBIDDEN)

        # Validar email del jugador
        white_email = game.white.email if game.white else None
        black_email = game.black.email if game.black else None

        if email != white_email and email != black_email:
            return Response({
                "result": False,
                "message": "Email does not match any player in this game"
            }, status=status.HTTP_403_FORBIDDEN)

        # Validar el resultado
        if otb_result not in ['w', 'b', '=']:
            return Response({
                "result": False,
                "message": "Invalid result value"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Asignar resultado
        if otb_result == 'w':
            game.result = Scores.WHITE
        elif otb_result == 'b':
            game.result = Scores.BLACK
        elif otb_result == '=':
            game.result = Scores.DRAW

        game.finished = True
        game.save()

        return Response({
            "result": True,
            "message": "Game updated by player"
        }, status=status.HTTP_200_OK)


class AdminUpdateGameAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        game_id = request.data.get('game_id')
        otb_result = request.data.get('otb_result', '').lower()

        # Buscar el juego
        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response({
                "result": False,
                "message": "Game does not exist"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Verificar que el usuario sea el administrador del torneo
        tournament_admin = game.round.tournament.administrativeUser
        if request.user != tournament_admin:
            return Response({
                "result": False,
                "message": "Only the user that create the tournament can update it"
            }, status=status.HTTP_403_FORBIDDEN)

        # Validar resultado
        if otb_result not in ['w', 'b', '=']:
            return Response({
                "result": False,
                "message": "Invalid result value"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Asignar el resultado
        if otb_result == 'w':
            game.result = Scores.WHITE
        elif otb_result == 'b':
            game.result = Scores.BLACK
        elif otb_result == '=':
            game.result = Scores.DRAW

        game.finished = True
        game.save()

        return Response({
            "result": True,
            "message": "Game updated by administrator"
        }, status=status.HTTP_200_OK)
