from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.mail import send_mail
from django.conf import settings
import json
from .models import Producto, Comentario, Cliente, Orden, OrdenItem, ComentarioProducto
from .forms import CustomUserCreationForm


def index(request):
    return render(request, 'members/taller_de_gas/index.html')


def servicios(request):
    return render(request, 'members/taller_de_gas/servicios.html')


def productos(request):
    lista_productos = Producto.objects.all()
    return render(request, 'members/taller_de_gas/productos.html', {'productos': lista_productos})


def contactos(request):
    mensaje_exito = None
    mensaje_error = None
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        email = request.POST.get('email')
        mensaje = request.POST.get('mensaje')
        if nombre and email and mensaje:
            try:
                send_mail(
                    subject=f'Nuevo mensaje de contacto de {nombre}',
                    message=f'Nombre: {nombre}\nCorreo: {email}\n\nMensaje:\n{mensaje}',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                    fail_silently=False,
                )
                mensaje_exito = 'Mensaje enviado correctamente. Te responderemos a la brevedad.'
            except Exception as e:
                mensaje_error = 'No se pudo enviar el mensaje. Inténtalo de nuevo más tarde.'
        else:
            mensaje_error = 'Por favor completa todos los campos.'
    return render(request, 'members/taller_de_gas/contactos.html', {
        'mensaje_exito': mensaje_exito,
        'mensaje_error': mensaje_error,
    })


def comentarios(request):
    if request.method == 'POST':
        nombre = request.POST.get('name')
        email = request.POST.get('email')
        calificacion = request.POST.get('rating')
        comentario = request.POST.get('comment')

        if nombre and email and calificacion and comentario:
            Comentario.objects.create(
                nombre=nombre,
                email=email,
                calificacion=int(calificacion),
                comentario=comentario,
            )
            messages.success(request, 'Comentario publicado - Gracias por tu opinion')
            return redirect('comentarios')
        else:
            messages.error(request, 'Por favor completa todos los campos')

    lista_comentarios = Comentario.objects.filter(activo=True)
    total_comentarios = lista_comentarios.count()
    promedio = round(
        sum(c.calificacion for c in lista_comentarios) / total_comentarios, 1
    ) if total_comentarios > 0 else 0.0

    return render(request, 'members/taller_de_gas/comentarios.html', {
        'comentarios': lista_comentarios,
        'promedio': promedio,
        'total_comentarios': total_comentarios,
    })


def carrito(request):
    return render(request, 'members/taller_de_gas/carrito.html')


def registro(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            try:
                send_mail(
                    subject='Bienvenido a GasParts - Tu cuenta ha sido creada',
                    message=f'Hola {user.username},\n\nGracias por registrarte en GasParts.\nTu cuenta ha sido creada exitosamente. Ya puedes iniciar sesion y comenzar a realizar tus compras.\n\nSaludos,\nEquipo GasParts',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                messages.success(request, 'Cuenta creada exitosamente. Se ha enviado un correo de confirmacion a tu email.')
            except Exception:
                messages.success(request, 'Cuenta creada exitosamente. (No se pudo enviar el correo de confirmacion.)')
            return redirect('index')
        else:
            messages.error(request, 'Corrige los errores en el formulario')
    else:
        form = CustomUserCreationForm()
    return render(request, 'members/taller_de_gas/registro.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Hola {user.username}, has iniciado sesion.')
            next_url = request.POST.get('next') or request.GET.get('next') or 'index'
            if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()) and next_url != 'index':
                next_url = 'index'
            return redirect(next_url)
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    else:
        form = AuthenticationForm()
    return render(request, 'members/taller_de_gas/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Has cerrado sesion correctamente.')
    return redirect('index')


@login_required
def mi_cuenta(request):
    cliente, _ = Cliente.objects.get_or_create(usuario=request.user)
    ordenes = Orden.objects.filter(cliente=cliente).order_by('-creado')
    return render(request, 'members/taller_de_gas/mi_cuenta.html', {
        'cliente': cliente,
        'ordenes': ordenes,
    })


@login_required
def pedidos(request):
    cliente, _ = Cliente.objects.get_or_create(usuario=request.user)
    ordenes = Orden.objects.filter(cliente=cliente).order_by('-creado')
    return render(request, 'members/taller_de_gas/pedidos.html', {
        'cliente': cliente,
        'ordenes': ordenes,
    })


@login_required
def informacion_envio(request):
    cliente, _ = Cliente.objects.get_or_create(usuario=request.user)
    if request.method == 'POST':
        cliente.telefono = request.POST.get('telefono', '').strip()
        cliente.direccion = request.POST.get('direccion', '').strip()
        cliente.ciudad = request.POST.get('ciudad', '').strip()
        cliente.save()
        messages.success(request, 'Informacion de envio actualizada correctamente.')
        return redirect('mi_cuenta')
    return render(request, 'members/taller_de_gas/informacion_envio.html', {'cliente': cliente})


def crear_orden(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Debes iniciar sesion para crear un pedido'}, status=401)
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON invalido'}, status=400)

    items = data.get('items', [])
    metodo_pago = data.get('metodo_pago', 'efectivo')

    if not items:
        return JsonResponse({'error': 'Carrito vacio'}, status=400)

    cliente, _ = Cliente.objects.get_or_create(usuario=request.user)

    if not cliente.telefono or not cliente.direccion or not cliente.ciudad:
        return JsonResponse({
            'error': 'Debes completar tu informacion de envio (telefono, direccion y ciudad) antes de confirmar el pedido.',
            'redirect': '/mi-cuenta/informacion-envio/'
        }, status=400)

    total = 0
    orden_items_data = []
    for item in items:
        producto = get_object_or_404(Producto, id=item['id'])
        cantidad = int(item.get('cantidad', 1))
        precio = producto.precio
        total += precio * cantidad
        orden_items_data.append((producto, cantidad, precio))

    orden = Orden.objects.create(cliente=cliente, estado='pendiente', total=total)
    for producto, cantidad, precio in orden_items_data:
        OrdenItem.objects.create(orden=orden, producto=producto, cantidad=cantidad, precio=precio)

    try:
        lineas = '\n'.join(
            f"- {producto.nombre} x{cantidad} = ${producto.precio * cantidad}"
            for producto, cantidad, precio in orden_items_data
        )
        send_mail(
            subject=f'Nuevo pedido #{orden.id} - GasParts',
            message=(
                f'Se ha realizado un nuevo pedido.\n\n'
                f'Pedido: #{orden.id}\n'
                f'Cliente: {cliente.usuario.username} ({cliente.usuario.email})\n'
                f'Telefono: {cliente.telefono or "Sin registrar"}\n'
                f'Direccion: {cliente.direccion or "Sin registrar"}\n'
                f'Ciudad: {cliente.ciudad or "Sin registrar"}\n'
                f'Metodo de pago: {metodo_pago}\n'
                f'Estado: {orden.get_estado_display()}\n'
                f'Fecha: {orden.creado.strftime("%d/%m/%Y %H:%M")}\n'
                f'Total: ${orden.total}\n\n'
                f'Productos:\n{lineas}\n'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
            fail_silently=False,
        )
    except Exception:
        pass

    return JsonResponse({
        'success': True,
        'orden_id': orden.id,
        'total': str(total),
        'mensaje': 'Pedido creado correctamente'
    })


def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    comentarios = ComentarioProducto.objects.filter(producto=producto, activo=True)
    total_comentarios = comentarios.count()
    promedio = round(
        sum(c.calificacion for c in comentarios) / total_comentarios, 1
    ) if total_comentarios > 0 else 0.0

    if request.method == 'POST' and request.user.is_authenticated:
        calificacion = request.POST.get('rating')
        comentario_texto = request.POST.get('comment')
        if calificacion and comentario_texto:
            ComentarioProducto.objects.create(
                producto=producto,
                usuario=request.user,
                nombre=request.user.username,
                calificacion=int(calificacion),
                comentario=comentario_texto,
            )
            messages.success(request, 'Comentario publicado correctamente')
            return redirect('producto_detalle', producto_id=producto.id)
        else:
            messages.error(request, 'Por favor completa todos los campos')

    return render(request, 'members/taller_de_gas/producto_detalle.html', {
        'producto': producto,
        'comentarios': comentarios,
        'promedio': promedio,
        'total_comentarios': total_comentarios,
    })


@login_required
def comentario_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        calificacion = request.POST.get('rating')
        comentario_texto = request.POST.get('comment')
        if calificacion and comentario_texto:
            ComentarioProducto.objects.create(
                producto=producto,
                usuario=request.user,
                nombre=request.user.username,
                calificacion=int(calificacion),
                comentario=comentario_texto,
            )
            messages.success(request, 'Comentario publicado correctamente')
        else:
            messages.error(request, 'Por favor completa todos los campos')
    return redirect('producto_detalle', producto_id=producto.id)
