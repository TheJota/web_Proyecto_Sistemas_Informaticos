from django.db import models
import requests
from django.core.exceptions import ValidationError
import inspect

class LichessAPIError(Exception):
    """Excepción personalizada para errores relacionados con la API de Lichess."""
    pass


class Player(models.Model):
    name = models.CharField(
        max_length=256,
        blank=True,
        null=True,
        verbose_name="Player name"
    )

    email = models.EmailField(
        max_length=256,
        blank=True,
        null=True,
        verbose_name="Player email",
    )

    country = models.CharField(
        max_length=2,
        blank=True,
        null=True,
        verbose_name="Country code (ISO 3166-1)"
    )

    lichess_username = models.CharField(
        max_length=150,
        unique=True,
        blank=True,
        null=True,
        verbose_name="Lichess username",
        db_index=True
    )

    lichess_rating_bullet = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Bullet Lichess"
    )

    lichess_rating_blitz = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Blitz Lichess"
    )

    lichess_rating_rapid = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Rapid Lichess"
    )

    lichess_rating_classical = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Classical Lichess"
    )

    fide_id = models.IntegerField(
        default=None,
        unique=True,
        blank=True,
        null=True,
        verbose_name="ID FIDE",
        db_index=True
    )

    fide_rating_blitz = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Blitz FIDE"
    )

    fide_rating_rapid = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Rapid FIDE"
    )

    fide_rating_classical = models.IntegerField(
        default=0,
        blank=True,
        null=True,
        verbose_name="Rating Classical FIDE"
    )

    creation_date = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Creation date"
    )

    update_date = models.DateTimeField(
        auto_now=True,
        verbose_name="Update date"
    )

    class Meta:
        verbose_name = "Player"
        verbose_name_plural = "Players"
        app_label = 'chess_models'

    def __str__(self):
        if self.lichess_username:
            return self.lichess_username
        elif self.name:
            return self.name
        else:
            return "Player without username or name"

    def save(self, *args, **kwargs):
        # Verificar si el jugador ya existe en la base de datos
        """ 
        Sobrescribe save() para:
        1. Actualizar en vez de duplicar jugadores con el mismo email, lichess_username o (name, email).
        2. Obtener datos de Lichess si lichess_username no es nulo.
        """
        existing_player = None

        # Buscar si hay un jugador con el mismo email o lichess_username
        if self.email:
            existing_player = Player.objects.filter(email=self.email).first()
        if not existing_player and self.lichess_username:
            existing_player = Player.objects.filter(lichess_username=self.lichess_username).first()
        if not existing_player and self.name and self.email:
            existing_player = Player.objects.filter(name=self.name, email=self.email).first()
        
        if existing_player:
            
            Player.objects.filter(id=existing_player.id).update(
            name=self.name,
            country=self.country,
            lichess_username=self.lichess_username,
            lichess_rating_bullet=self.lichess_rating_bullet,
            lichess_rating_blitz=self.lichess_rating_blitz,
            lichess_rating_rapid=self.lichess_rating_rapid,
            lichess_rating_classical=self.lichess_rating_classical,
            fide_id=self.fide_id,
            fide_rating_blitz=self.fide_rating_blitz,
            fide_rating_rapid=self.fide_rating_rapid,
            fide_rating_classical=self.fide_rating_classical,
            )
            updated_player = Player.objects.get(id=existing_player.id)
            self.id= updated_player.id
            return updated_player  

        # Si tiene username en Lichess, obtener datos de la API
        if self.lichess_username:
            self.get_lichess_user_ratings()

        super().save(*args, **kwargs)


    def check_lichess_user_exists(self):
        """Comprueba si el usuario existe en Lichess."""
        if not self.lichess_username:
            return False

        url = f"https://lichess.org/api/user/{self.lichess_username}"
        response = requests.get(url)
        return response.status_code == 200

    def get_lichess_user_ratings(self):
        """Obtiene las clasificaciones del jugador desde Lichess y las actualiza en el modelo."""
        if not self.lichess_username:
            return

        url = f"https://lichess.org/api/user/{self.lichess_username}"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            raise LichessAPIError(f"No se pudo obtener datos de Lichess: {e}")
        
        perfs = data.get("perfs", {})

        self.lichess_rating_bullet = perfs.get("bullet", {}).get("rating", 0)
        self.lichess_rating_blitz = perfs.get("blitz", {}).get("rating", 0)
        self.lichess_rating_rapid = perfs.get("rapid", {}).get("rating", 0)
        self.lichess_rating_classical = perfs.get("classical", {}).get("rating", 0)
        
