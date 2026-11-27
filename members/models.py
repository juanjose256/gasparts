from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Producto(models.Model):
    # Categorías de productos de gas
    CATEGORIA_CHOICES = [
        ('conversion_gnv', 'Conversion GNV'),
        ('conversion_glp', 'Conversion GLP'),
        ('reguladores', 'Reguladores'),
        ('tanques', 'Tanques'),
        ('valvulas', 'Válvulas'),
        ('inyectores', 'Inyectores'),
        ('filtros', 'Filtros'),
        ('electronica', 'Electrónica'),
        ('conexiones', 'Conexiones'),
        ('switch', 'Switch'),
        ('otro', 'Otro'),
    ]

    DISPONIBILIDAD_CHOICES = [
        ('disponible', 'Disponible'),
        ('agotado', 'Agotado'),
        ('preventa', 'Preventa'),
    ]

    categoria = models.CharField(max_length=50, choices=CATEGORIA_CHOICES, default='otro')
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    disponibilidad = models.CharField(
        max_length=20,
        choices=DISPONIBILIDAD_CHOICES,
        default='disponible'
    )
    # Ruta relativa a la imagen en /static/ (ej: 'members/IMEGENES/glp.jpeg')
    imagen = models.CharField(max_length=300, blank=True, default='')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['categoria', 'nombre']

    def __str__(self):
        return f"{self.nombre} (${self.precio})"


class Comentario(models.Model):
    CALIFICACION_CHOICES = [(i, f"{i} {'★' * i}") for i in range(1, 6)]

    nombre = models.CharField(max_length=100)
    email = models.EmailField()
    calificacion = models.PositiveSmallIntegerField(choices=CALIFICACION_CHOICES)
    comentario = models.TextField()
    creado = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Comentario'
        verbose_name_plural = 'Comentarios'
        ordering = ['-creado']

    def __str__(self):
        return f"{self.nombre} - {self.calificacion}★"


class Proveedor(models.Model):
    nombre = models.CharField(max_length=200)
    contacto = models.CharField(max_length=200, blank=True, default='')
    telefono = models.CharField(max_length=30, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    direccion = models.TextField(blank=True, default='')
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Cliente(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cliente')
    telefono = models.CharField(max_length=30, blank=True, default='')
    direccion = models.TextField(blank=True, default='')
    ciudad = models.CharField(max_length=100, blank=True, default='')
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['usuario__username']

    def __str__(self):
        return self.usuario.username


class Orden(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('procesando', 'Procesando'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='ordenes')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Orden'
        verbose_name_plural = 'Ordenes'
        ordering = ['-creado']

    def __str__(self):
        return f"Orden #{self.id} - {self.cliente.usuario.username}"


class OrdenItem(models.Model):
    orden = models.ForeignKey(Orden, on_delete=models.CASCADE, related_name='items')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    precio = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Item de Orden'
        verbose_name_plural = 'Items de Orden'

    def subtotal(self):
        return self.precio * self.cantidad

    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre}"


@receiver(post_save, sender=User)
def crear_cliente_automatico(sender, instance, created, **kwargs):
    if created:
        Cliente.objects.create(usuario=instance)


class ComentarioProducto(models.Model):
    CALIFICACION_CHOICES = [(i, f"{i} {'★' * i}") for i in range(1, 6)]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='comentarios_producto')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100)
    calificacion = models.PositiveSmallIntegerField(choices=CALIFICACION_CHOICES)
    comentario = models.TextField()
    creado = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Comentario de Producto'
        verbose_name_plural = 'Comentarios de Producto'
        ordering = ['-creado']

    def __str__(self):
        return f"{self.producto.nombre} - {self.calificacion}★"
