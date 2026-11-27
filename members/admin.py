from django.contrib import admin
from .models import Producto, Comentario, Proveedor, Cliente, Orden, OrdenItem, ComentarioProducto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio', 'disponibilidad', 'creado')
    list_filter = ('categoria', 'disponibilidad')
    search_fields = ('nombre', 'descripcion')
    list_editable = ('precio', 'disponibilidad')


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'calificacion', 'activo', 'creado')
    list_filter = ('calificacion', 'activo', 'creado')
    search_fields = ('nombre', 'email', 'comentario')
    list_editable = ('activo',)


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'telefono', 'email', 'creado')
    search_fields = ('nombre', 'email', 'contacto')


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono', 'ciudad', 'creado')
    search_fields = ('usuario__username', 'usuario__email', 'telefono')


class OrdenItemInline(admin.TabularInline):
    model = OrdenItem
    extra = 0


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'estado', 'total', 'creado')
    list_filter = ('estado', 'creado')
    search_fields = ('cliente__usuario__username',)
    list_editable = ('estado',)
    inlines = [OrdenItemInline]


@admin.register(OrdenItem)
class OrdenItemAdmin(admin.ModelAdmin):
    list_display = ('orden', 'producto', 'cantidad', 'precio')
    list_filter = ('orden__estado',)


@admin.register(ComentarioProducto)
class ComentarioProductoAdmin(admin.ModelAdmin):
    list_display = ('producto', 'nombre', 'calificacion', 'activo', 'creado')
    list_filter = ('calificacion', 'activo', 'creado')
    search_fields = ('nombre', 'comentario', 'producto__nombre')
    list_editable = ('activo',)
