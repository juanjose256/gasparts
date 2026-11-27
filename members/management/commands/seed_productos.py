from django.core.management import call_command
from django.core.management.base import BaseCommand

from members.models import Producto


class Command(BaseCommand):
    help = "Carga los productos iniciales solo si la tabla de productos está vacía."

    def handle(self, *args, **options):
        if Producto.objects.exists():
            self.stdout.write("Ya hay productos; no se carga nada.")
            return
        call_command("loaddata", "productos")
        self.stdout.write(self.style.SUCCESS("Productos iniciales cargados."))
