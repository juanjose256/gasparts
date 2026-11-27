from django.urls import path
from . import views
from . import admin_views

urlpatterns = [
    path('', views.index, name='index'),
    path('servicios/', views.servicios, name='servicios'),
    path('productos/', views.productos, name='productos'),
    path('productos/<int:producto_id>/', views.detalle_producto, name='producto_detalle'),
    path('productos/<int:producto_id>/comentario/', views.comentario_producto, name='agregar_comentario'),
    path('contactos/', views.contactos, name='contactos'),
    path('comentarios/', views.comentarios, name='comentarios'),
    path('carrito/', views.carrito, name='carrito'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('mi-cuenta/', views.mi_cuenta, name='mi_cuenta'),
    path('mi-cuenta/informacion-envio/', views.informacion_envio, name='informacion_envio'),
    path('pedidos/', views.pedidos, name='pedidos'),
    path('pedidos/crear/', views.crear_orden, name='crear_orden'),
    path('admin-panel/', admin_views.admin_panel, name='admin_panel'),
    path('admin-panel/productos/', admin_views.admin_productos, name='admin_productos'),
    path('admin-panel/productos/nuevo/', admin_views.admin_producto_nuevo, name='admin_producto_nuevo'),
    path('admin-panel/productos/<int:pk>/editar/', admin_views.admin_producto_editar, name='admin_producto_editar'),
    path('admin-panel/productos/<int:pk>/eliminar/', admin_views.admin_producto_eliminar, name='admin_producto_eliminar'),
    path('admin-panel/ordenes/', admin_views.admin_ordenes, name='admin_ordenes'),
    path('admin-panel/ordenes/<int:pk>/estado/', admin_views.admin_orden_estado, name='admin_orden_estado'),
]
