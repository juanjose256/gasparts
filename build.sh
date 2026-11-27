#!/usr/bin/env bash
# Script de construcción para Render: se ejecuta en cada deploy.
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Carga los 10 productos iniciales SOLO si la tabla está vacía
python manage.py seed_productos

# Crea el administrador si no existe (usa las variables DJANGO_SUPERUSER_*)
python manage.py createsuperuser --no-input || true
