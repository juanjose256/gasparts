// ============================================
// Funcionalidad Carrito y Popups - GasParts
// ============================================

// Estado del carrito
let cart = JSON.parse(localStorage.getItem('cart')) || [];

// Datos de productos
const products = {
    1: { name: "Kit de Conversion GNV", price: 8500, image: "/static/members/IMEGENES/gnv.jpeg" },
    2: { name: "Kit de Conversion GLP", price: 7200, image: "/static/members/IMEGENES/glp.jpeg" },
    3: { name: "Regulador de Presion GPL", price: 2800, image: "/static/members/IMEGENES/media.webp" },
    4: { name: "Tanque Toroidal GLP 60L", price: 12500, image: "/static/members/IMEGENES/tanqueG.jpg" },
    5: { name: "Multivalvula para Tanque", price: 1850, image: "/static/members/IMEGENES/multivalvula.webp" },
    6: { name: "Juego de Inyectores GPL", price: 3200, image: "/static/members/IMEGENES/InyectorGLP.webp" },
    7: { name: "Filtro de Gasolina/Gas", price: 650, image: "/static/members/IMEGENES/filtro.jpg" },
    8: { name: "ECU de Control GPL", price: 4500, image: "/static/members/IMEGENES/control.webp" },
    9: { name: "Kit de Conexiones y Mangueras", price: 1200, image: "/static/members/IMEGENES/mangueras.jpg" },
    10: { name: "Selector Gasolina/Gas", price: 890, image: "/static/members/IMEGENES/selector.webp" }
};

// ============================================
// Funciones del Carrito
// ============================================

function addToCart(productId) {
    const existingItem = cart.find(item => item.id === productId);
    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push({
            id: productId,
            quantity: 1,
            ...products[productId]
        });
    }
    saveCart();
    showNotification(products[productId].name + " agregado al carrito");
    updateCartBadge();
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.id !== productId);
    saveCart();
    updateCartBadge();
    if (window.location.pathname.includes('/carrito/')) {
        renderCart();
    }
}

function updateQuantity(productId, delta) {
    const item = cart.find(i => i.id === productId);
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) {
            removeFromCart(productId);
        } else {
            saveCart();
            updateCartBadge();
            if (window.location.pathname.includes('/carrito/')) {
                renderCart();
            }
        }
    }
}

function getCart() { var c = JSON.parse(localStorage.getItem("cart")) || []; return c.filter(function(i){ return i && i.id && i.nombre && i.precio && i.cantidad && i.imagen; }); }
function saveCart(cart) { if (cart !== undefined) localStorage.setItem("cart", JSON.stringify(cart)); }


function getCartCount() {
    return getCart().reduce((sum, item) => sum + item.cantidad, 0);
}

function getCartTotal() {
    return getCart().reduce((sum, item) => sum + (item.precio * item.cantidad), 0);
}

function updateCartBadge() {
    const count = getCartCount();
    const badges = document.querySelectorAll('#cart-badge, #top-cart-badge');
    badges.forEach(badge => {
        badge.textContent = count;
        badge.style.display = count > 0 ? 'flex' : 'none';
    });
}

function showNotification(message) {
    const notification = document.getElementById('notification');
    if (notification) {
        notification.querySelector('.notification-text').textContent = message;
        notification.classList.add('show');
        setTimeout(() => notification.classList.remove('show'), 3000);
    } else {
        createNotification(message);
    }
}

function createNotification(message) {
    const notif = document.createElement('div');
    notif.id = 'notification';
    notif.className = 'notification show';
    notif.innerHTML = `
        <span class="notification-text">${message}</span>
        <span class="notification-close">&times;</span>
    `;
    notif.querySelector('.notification-close').onclick = () => notif.classList.remove('show');
    document.body.appendChild(notif);
    setTimeout(() => notif.classList.remove('show'), 3000);
}

// ============================================
// Renderizar Carrito
// ============================================

function renderCart() {
    const cartItems = document.getElementById('cart-items');
    const cartEmpty = document.getElementById('cart-empty');
    const cartSummary = document.getElementById('cart-summary');
    
    if (!cartItems || !cartEmpty || !cartSummary) return;

    var cart = getCart();
    if (cart.length === 0) {
        cartItems.style.display = 'none';
        cartEmpty.style.display = 'block';
        cartSummary.style.display = 'none';
    } else {
        cartItems.style.display = 'block';
        cartEmpty.style.display = 'none';
        cartSummary.style.display = 'block';

        document.getElementById('cart-items-list').innerHTML = cart.map(item => `
            <div class="cart-item">
                <div class="cart-item-image" style="background-image: url('${item.image}')"></div>
                <div class="cart-item-details">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">$${item.price.toLocaleString()}</div>
                </div>
                <div class="cart-item-quantity">
                    <button class="qty-btn" onclick="updateQuantity(${item.id}, -1)">−</button>
                    <span>${item.quantity}</span>
                    <button class="qty-btn" onclick="updateQuantity(${item.id}, 1)">+</button>
                </div>
                <div class="cart-item-total">$${(item.price * item.quantity).toLocaleString()}</div>
                <button class="remove-btn" onclick="removeFromCart(${item.id})">✕</button>
            </div>
        `).join('');

        document.getElementById('cart-total').textContent = getCartTotal().toLocaleString();
    }
    updateCartBadge();
}

// ============================================
// metodos de pago
// ============================================

function openPayment(method) {
    const total = getCartTotal();
    let content = '';
    
    if (method === 'tarjeta') {
        content = `
            <div class="payment-form">
                <p style="color:#64748b;margin-bottom:20px;">Total a pagar: <strong>$${total.toLocaleString()}</strong></p>
                <form onsubmit="processPayment(event,'tarjeta')" class="popup-form">
                    <input type="text" placeholder="Nombre del titular" required>
                    <input type="text" placeholder="Numero de tarjeta (XXXX XXXX XXXX XXXX)" required>
                    <div class="form-row">
                        <input type="text" placeholder="MM/AA" style="flex:1" required>
                        <input type="text" placeholder="CVV" style="flex:1" required>
                    </div>
                    <button type="submit" class="popup-submit">Procesar Pago</button>
                </form>
                <p style="font-size:12px;color:#888;margin-top:15px;">* Tus datos estan seguros. Usamos encriptacion SSL.</p>
            </div>
        `;
    } else if (method === 'spei') {
        content = `
            <div class="payment-form">
                <p style="color:#64748b;margin-bottom:20px;">Total a pagar: <strong>$${total.toLocaleString()}</strong></p>
                <div style="background:#f8fafc;padding:20px;border-radius:10px;margin-bottom:20px;">
                    <h4 style="color:#0077b6;margin-bottom:10px;">Datos para transferencia SPEI:</h4>
                    <p style="font-size:14px;color:#475569;">Banco: BBVA</p>
                    <p style="font-size:14px;color:#475569;">Cuenta: 1234 5678 90</p>
                    <p style="font-size:14px;color:#475569;">CLABE: 012345678901234567</p>
                    <p style="font-size:14px;color:#475569;">A nombre de: GasParts Refaccionaria</p>
                </div>
                <form onsubmit="processPayment(event,'spei')" class="popup-form">
                    <input type="text" placeholder="Nombre del depositante" required>
                    <input type="text" placeholder="Referencia del pago" required>
                    <input type="date" required>
                    <button type="submit" class="popup-submit">Confirmar Transferencia</button>
                </form>
            </div>
        `;
    } else if (method === 'efectivo') {
        content = `
            <div class="payment-form">
                <p style="color:#64748b;margin-bottom:20px;">Total a pagar: <strong>$${total.toLocaleString()}</strong></p>
                <div style="background:#f0f9ff;padding:20px;border-radius:10px;margin-bottom:20px;border:1px solid #00b4d8;">
                    <p style="color:#0077b6;font-weight:600;">📍 Puedes pagar en nuestra sucursal:</p>
                    <p style="font-size:14px;color:#475569;">Blvd. Diaz Ordaz #1234</p>
                    <p style="font-size:14px;color:#475569;">Monterrey, Nuevo Leon</p>
                    <p style="font-size:14px;color:#475569;">Lunes a Viernes: 8am - 7pm</p>
                    <p style="font-size:14px;color:#475569;">Sabados: 9am - 3pm</p>
                </div>
                <form onsubmit="processPayment(event,'efectivo')" class="popup-form">
                    <input type="text" placeholder="Tu nombre completo" required>
                    <input type="tel" placeholder="Tu telefono" required>
                    <textarea placeholder="Notas adicionales" rows="3"></textarea>
                    <button type="submit" class="popup-submit">Reservar Productos</button>
                </form>
            </div>
        `;
    }
    
    const overlay = document.getElementById('popup-overlay');
    const modal = document.getElementById('popup-modal');
    overlay.classList.add('show');
    modal.classList.add('show');
    modal.innerHTML = `
        <div class="popup-header">
            <h3>Pagar Pedido</h3>
            <button class="popup-close" onclick="closePopup()">&times;</button>
        </div>
        <div class="popup-body">
            ${content}
        </div>
    `;
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

async function processPayment(method) {
    var cart = getCart();
    if (cart.length === 0) {
        showNotification('Tu carrito esta vacio');
        closePopup();
        return;
    }

    const items = cart.map(item => ({
        id: item.id,
        cantidad: item.cantidad,
        precio: item.precio
    }));
    const total = getCartTotal();

    try {
        const response = await fetch('/pedidos/crear/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ items, metodo_pago: method })
        });

        const result = await response.json();

        if (response.ok && result.success) {
            showNotification('Pedido #' + result.orden_id + ' creado - Total: $' + result.total);
            cerrarPago();
            saveCart([]);
            if (typeof updateCartBadge === 'function') updateCartBadge();
            renderCarritoPage();
            if (window.location.pathname.includes('/carrito/')) {
                renderCart();
            }
            return;
        } else if (response.status === 401) {
            showNotification('Debes iniciar sesion para registrar tu pedido');
            closePopup();
            window.location.href = '/login/';
            return;
        } else if (response.status === 400 && result.redirect) {
            mostrarModalEnvioRequerido(result.error || 'Completa tu informacion de envio antes de confirmar el pedido', result.redirect);
            return;
        } else {
            showNotification('Error: ' + (result.error || 'No se pudo crear el pedido'));
            return;
        }
    } catch (err) {
        showNotification('Error al crear el pedido');
        return;
    }
}

function mostrarModalEnvioRequerido(mensaje, urlRedirect) {
    const overlay = document.getElementById('popup-overlay');
    const modal = document.getElementById('popup-modal');
    if (!overlay || !modal) return;

    overlay.classList.add('show');
    modal.classList.add('show');
    modal.innerHTML = `
        <div class="popup-header">
            <h3>Informacion de envio requerida</h3>
            <button class="popup-close" onclick="closePopup()">&times;</button>
        </div>
        <div class="popup-body" style="text-align:center;">
            <p style="color:#64748b; margin-bottom:24px; font-size:15px;">${mensaje}</p>
            <div style="display:flex; gap:12px; justify-content:center;">
                <button class="btn btn-ghost" onclick="closePopup()" style="flex:1;">Cerrar</button>
                <button class="btn btn-primary" onclick="window.location.href='${urlRedirect}'; closePopup();" style="flex:1;">Completar informacion</button>
            </div>
        </div>
    `;
}

// ============================================
// Popups / Modals
// ============================================

function openPopup(type) {
    const overlay = document.getElementById('popup-overlay');
    const modal = document.getElementById('popup-modal');
    if (!overlay || !modal) return;

    overlay.classList.add('show');
    modal.classList.add('show');

    if (type === 'contact') {
        modal.innerHTML = getContactForm();
    } else if (type === 'confirm-cart') {
        modal.innerHTML = getCartConfirm();
    } else if (type === 'product-detail') {
        modal.innerHTML = getProductDetail();
    }
}

function closePopup() {
    const overlay = document.getElementById('popup-overlay');
    const modal = document.getElementById('popup-modal');
    if (overlay) overlay.classList.remove('show');
    if (modal) modal.classList.remove('show');
}

function getContactForm() {
    return `
        <div class="popup-header">
            <h3>Solicitar Informacion</h3>
            <button class="popup-close" onclick="closePopup()">&times;</button>
        </div>
        <div class="popup-body">
            <form onsubmit="submitContact(event)" class="popup-form">
                <input type="text" placeholder="Nombre completo" required>
                <input type="tel" placeholder="Telefono" required>
                <input type="email" placeholder="Correo electronico">
                <textarea placeholder="Mensaje / Pregunta" rows="4" required></textarea>
                <button type="submit" class="popup-submit">Enviar Solicitud</button>
            </form>
        </div>
    `;
}

function getCartConfirm() {
    const total = getCartTotal();
    return `
        <div class="popup-header">
            <h3>Resumen del Carrito</h3>
            <button class="popup-close" onclick="closePopup()">&times;</button>
        </div>
        <div class="popup-body">
            <div class="cart-confirm-summary">
                ${cart.map(item => `
                    <div class="confirm-item">
                        <span>${item.name} x ${item.quantity}</span>
                        <span>$${(item.price * item.quantity).toLocaleString()}</span>
                    </div>
                `).join('')}
                <div class="confirm-total">
                    <strong>Total: $${total.toLocaleString()}</strong>
                </div>
            </div>
            <div style="display:flex;gap:10px;margin-top:15px;">
                <button class="popup-submit" onclick="window.location.href='/carrito/'" style="flex:1;">Ver Detalles</button>
                <button class="btn-secondary" onclick="closePopup()" style="flex:1;">Seguir Comprando</button>
            </div>
        </div>
    `;
}

function getProductDetail() {
    return `
        <div class="popup-header">
            <h3>Filtro de Productos</h3>
            <button class="popup-close" onclick="closePopup()">&times;</button>
        </div>
        <div class="popup-body">
            <p style="color:#666;margin-bottom:15px;">Selecciona la categoria de productos que deseas ver:</p>
            <div class="popup-categories">
                <button onclick="filterProducts('all')" class="cat-btn active">Todos</button>
                <button onclick="filterProducts('GNV')" class="cat-btn">GNV</button>
                <button onclick="filterProducts('GLP')" class="cat-btn">GLP</button>
                <button onclick="filterProducts('tanque')" class="cat-btn">Tanques</button>
                <button onclick="filterProducts('valvula')" class="cat-btn">Valvulas</button>
                <button onclick="filterProducts('inyector')" class="cat-btn">Inyectores</button>
                <button onclick="filterProducts('filtro')" class="cat-btn">Filtros</button>
                <button onclick="filterProducts('elect')" class="cat-btn">Electronica</button>
            </div>
        </div>
    `;
}

function filterProducts(category) {
    document.querySelectorAll('.cat-btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    const cards = document.querySelectorAll('.product-card');
    cards.forEach(card => {
        const categoryEl = card.querySelector('.product-category');
        if (category === 'all' || !categoryEl || categoryEl.textContent.toLowerCase().includes(category.toLowerCase())) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

function submitContact(e) {
    e.preventDefault();
    showNotification('Solicitud enviada - Te contactaremos pronto');
    closePopup();
}

function confirmOrder() {
    cart = [];
    saveCart();
    showNotification('Pedido confirmado - Gracias por tu compra');
    closePopup();
    updateCartBadge();
    if (window.location.pathname.includes('/carrito/')) {
        renderCart();
    }
}

// ============================================
// Inicializacion
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    updateCartBadge();
    
    // Renderizar carrito si estamos en la pagina
    if (window.location.pathname.includes('/carrito/')) {
        renderCart();
    }

    // Cerrar popup al hacer click fuera
    const overlay = document.getElementById('popup-overlay');
    if (overlay) {
        overlay.addEventListener('click', function(e) {
            if (e.target === this) closePopup();
        });
    }

    // Agregar productos al carrito desde botones
    document.querySelectorAll('.add-to-cart').forEach(btn => {
        btn.addEventListener('click', function() {
            const id = parseInt(this.dataset.id);
            addToCart(id);
        });
    });

    // Menú móvil
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mainNav = document.getElementById('main-nav');
    if (mobileMenuBtn && mainNav) {
        mobileMenuBtn.addEventListener('click', () => {
            const navList = mainNav.querySelector('.nav-list');
            const isOpen = navList.classList.contains('open');
            if (isOpen) {
                navList.classList.remove('open');
                mobileMenuBtn.setAttribute('aria-expanded', 'false');
            } else {
                navList.classList.add('open');
                mobileMenuBtn.setAttribute('aria-expanded', 'true');
            }
        });
    }
});

// Renderizado de la pagina del carrito
function renderCarritoPage() {
    var container = document.getElementById('carrito-items');
    if (!container) return;
    var cart = getCart();
    var cart = getCart();
    if (cart.length === 0) {
        container.innerHTML = '<p class="carrito-vacio">Tu carrito esta vacio. <a href="/productos/">Ver productos</a></p>';
        var res = document.getElementById('carrito-resumen');
        if (res) res.style.display = 'none';
        return;
    }
    var res = document.getElementById('carrito-resumen');
    if (res) res.style.display = 'block';
    container.innerHTML = cart.map(function (item, idx) {
        return '<div class="cart-item-row"><img src="' + item.imagen + '" alt="' + item.nombre + '"><div class="cart-item-info"><h4>' + item.nombre + '</h4><p class="cart-item-precio">$' + item.precio + ' c/u</p></div><div class="cart-item-qty"><button onclick="cambiarCantidad(' + idx + ', -1)">-</button><span>' + item.cantidad + '</span><button onclick="cambiarCantidad(' + idx + ', 1)">+</button></div><div class="cart-item-subtotal">$' + (item.precio * item.cantidad).toFixed(2) + '</div><button class="cart-item-remove" onclick="eliminarItem(' + idx + ')">X</button></div>';
    }).join('');
    actualizarResumen();
}
function cambiarCantidad(idx, delta) {
    var cart = getCart();
    if (!cart[idx]) return;
    cart[idx].cantidad += delta;
    if (cart[idx].cantidad < 1) cart[idx].cantidad = 1;
    saveCart(cart);
    renderCarritoPage();
    updateCartBadge();
}
function eliminarItem(idx) {
    var cart = getCart();
    cart.splice(idx, 1);
    saveCart(cart);
    renderCarritoPage();
    updateCartBadge();
}
function vaciarCarrito() {
    saveCart([]);
    renderCarritoPage();
    updateCartBadge();
}
function actualizarResumen() {
    var cart = getCart();
    var subtotal = cart.reduce(function (s, i) { return s + i.precio * i.cantidad; }, 0);
    var el1 = document.getElementById('resumen-subtotal');
    var el2 = document.getElementById('resumen-total');
    if (el1) el1.textContent = '$' + subtotal.toFixed(2);
    if (el2) el2.textContent = '$' + subtotal.toFixed(2);
}
function irAPagar() { processPayment(); }
document.addEventListener('DOMContentLoaded', function () { renderCarritoPage(); });


function agregarAlCarrito(id, nombre, precio, imagen) {
    try {
        var cart = JSON.parse(localStorage.getItem('cart') || '[]');
        if (!Array.isArray(cart)) cart = [];
        var existing = null;
        for (var i = 0; i < cart.length; i++) {
            if (cart[i].id === id) { existing = cart[i]; break; }
        }
        if (existing) { existing.cantidad = (existing.cantidad || 0) + 1; }
        else { cart.push({ id: id, nombre: nombre, precio: parseFloat(precio) || 0, imagen: imagen, cantidad: 1 }); }
        localStorage.setItem('cart', JSON.stringify(cart));
        if (typeof updateCartBadge === 'function') updateCartBadge();
        alert('Producto agregado al carrito');
    } catch (err) {
        alert('Error al agregar: ' + err.message);
    }
}

function abrirDetalle(id, nombre, cat, desc, precio, stock, imagen) {
    document.getElementById('modal-img').src = imagen;
    document.getElementById('modal-cat').textContent = cat;
    document.getElementById('modal-nombre').textContent = nombre;
    document.getElementById('modal-desc').textContent = desc;
    document.getElementById('modal-precio').textContent = '$' + parseFloat(precio).toFixed(2);
    document.getElementById('modal-stock').textContent = stock > 0 ? 'En stock (' + stock + ' disponibles)' : 'Sin stock';
    document.getElementById('modal-comprar').onclick = function(){ agregarAlCarrito(id, nombre, precio, imagen); cerrarDetalle(); };
    document.getElementById('detalle-modal').style.display = 'flex';
}
function cerrarDetalle() { document.getElementById('detalle-modal').style.display = 'none'; }


function abrirImagen(src, titulo) {
    var img = document.getElementById('lightbox-img');
    var t = document.getElementById('lightbox-titulo');
    img.src = src;
    t.textContent = titulo;
    document.getElementById('lightbox-modal').style.display = 'flex';
}
function cerrarImagen() { document.getElementById('lightbox-modal').style.display = 'none'; }


function abrirPago() {
    var cart = getCart();
    if (cart.length === 0) { showNotification('Tu carrito esta vacio'); return; }
    document.getElementById('pago-modal').style.display = 'flex';
    mostrarPago('tarjeta');
}
function cerrarPago() { document.getElementById('pago-modal').style.display = 'none'; }
function mostrarPago(metodo) {
    document.getElementById('pago-tarjeta').style.display = (metodo === 'tarjeta') ? 'block' : 'none';
    document.getElementById('pago-efectivo').style.display = (metodo === 'efectivo') ? 'block' : 'none';
    document.getElementById('tab-tarjeta').className = (metodo === 'tarjeta') ? 'btn btn-primary' : 'btn btn-ghost';
    document.getElementById('tab-efectivo').className = (metodo === 'efectivo') ? 'btn btn-primary' : 'btn btn-ghost';
}
async function confirmarPago() {
    var metodo = document.getElementById('pago-tarjeta').style.display === 'block' ? 'tarjeta' : 'efectivo';
    if (metodo === 'tarjeta') {
        var num = document.getElementById('card-numero').value.replace(/\s/g, '');
        var nom = document.getElementById('card-nombre').value.trim();
        var venc = document.getElementById('card-venc').value.trim();
        var cvv = document.getElementById('card-cvv').value.trim();
        if (num.length < 13 || nom === '' || venc.length < 4 || cvv.length < 3) {
            showNotification('Completa correctamente los datos de la tarjeta');
            return;
        }
    }
    await processPayment(metodo);
}
