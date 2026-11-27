from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Producto, Orden
from .forms import ProductoForm

def es_admin(u): return u.is_authenticated and u.is_staff

@login_required
@user_passes_test(es_admin)
def admin_panel(request):
    return render(request, 'members/taller_de_gas/admin_panel.html', {
        'n_productos': Producto.objects.count(),
        'n_ordenes': Orden.objects.count(),
        'n_usuarios': __import__('django.contrib.auth.models', fromlist=['User']).User.objects.count(),
        'productos': Producto.objects.all()[:10],
        'ordenes': Orden.objects.all().order_by('-creado')[:10],
    })

@login_required
@user_passes_test(es_admin)
def admin_productos(request):
    return render(request, 'members/taller_de_gas/admin_productos.html', {'productos': Producto.objects.all()})

@login_required
@user_passes_test(es_admin)
def admin_producto_nuevo(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado')
            return redirect('admin_productos')
    else:
        form = ProductoForm()
    return render(request, 'members/taller_de_gas/admin_producto_form.html', {'form': form, 'titulo': 'Nuevo producto'})

@login_required
@user_passes_test(es_admin)
def admin_producto_editar(request, pk):
    prod = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=prod)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado')
            return redirect('admin_productos')
    else:
        form = ProductoForm(instance=prod)
    return render(request, 'members/taller_de_gas/admin_producto_form.html', {'form': form, 'titulo': 'Editar producto'})

@login_required
@user_passes_test(es_admin)
def admin_producto_eliminar(request, pk):
    prod = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        prod.delete()
        messages.success(request, 'Producto eliminado')
        return redirect('admin_productos')
    return render(request, 'members/taller_de_gas/admin_producto_eliminar.html', {'producto': prod})

@login_required
@user_passes_test(es_admin)
def admin_ordenes(request):
    return render(request, 'members/taller_de_gas/admin_ordenes.html', {'ordenes': Orden.objects.all().order_by('-creado')})

@login_required
@user_passes_test(es_admin)
def admin_orden_estado(request, pk):
    orden = get_object_or_404(Orden, pk=pk)
    if request.method == 'POST':
        orden.estado = request.POST.get('estado', orden.estado)
        orden.save()
        messages.success(request, 'Estado actualizado')
        return redirect('admin_ordenes')
    return render(request, 'members/taller_de_gas/admin_orden_estado.html', {'orden': orden})
