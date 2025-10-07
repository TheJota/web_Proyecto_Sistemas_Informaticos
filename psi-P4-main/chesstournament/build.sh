#!/usr/bin/env bash

set -o errexit # Exit on error

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate

# Crear superusuario
export DJANGO_SUPERUSER_PASSWORD=alumnodb
export DJANGO_SUPERUSER_USERNAME=alumnodb
export DJANGO_SUPERUSER_EMAIL=alumnodb@uam.es
# solo createsuperuser si no existe
