document.addEventListener("DOMContentLoaded", function () {
    const hoy = new Date();
    const yyyy = hoy.getFullYear();
    const mm = String(hoy.getMonth() + 1).padStart(2, '0');
    const dd = String(hoy.getDate()).padStart(2, '0');
    document.getElementById('fecha').value = `${yyyy}-${mm}-${dd}`;
});

let productosAgregados = [];

function agregarProducto() {
    const producto = document.getElementById('producto').value.trim();
    const cantidad = parseFloat(document.getElementById('cantidad').value) || 0;
    const precio = parseFloat(document.getElementById('precio').value) || 0;

    // Solo validar los datos del producto
    if (!producto || cantidad <= 0 || precio <= 0) {
        mostrarFacturaModal('Completa los datos del producto correctamente.', 'Advertencia');
        return;
    }

    productosAgregados.push({
        producto,
        cantidad,
        precio,
        total: cantidad * precio
    });

    document.getElementById('producto').value = '';
    document.getElementById('cantidad').value = 1;
    document.getElementById('precio').value = '';

    renderTablaProductos();
}

function renderTablaProductos() {
    const tbody = document.querySelector('#tabla-productos tbody');
    tbody.innerHTML = '';
    let totalFactura = 0;
    productosAgregados.forEach((p, idx) => {
        totalFactura += p.total;
        tbody.innerHTML += `
            <tr>
                <td>${p.producto}</td>
                <td>${p.cantidad}</td>
                <td>$${p.precio.toLocaleString('es-CO', { maximumFractionDigits: 0 })}</td>
                <td>$${p.total.toLocaleString('es-CO', { maximumFractionDigits: 0 })}</td>
                <td><button type="button" class="btn btn-danger btn-sm" onclick="eliminarProducto(${idx})">Eliminar</button></td>
            </tr>
        `;
    });
    document.getElementById('total-factura').textContent = totalFactura.toLocaleString('es-CO', { maximumFractionDigits: 0 });
}

function eliminarProducto(idx) {
    productosAgregados.splice(idx, 1);
    renderTablaProductos();
}

function mostrarFacturaModal(mensaje, titulo = "Mensaje") {
    document.getElementById('facturaModalLabel').textContent = titulo;
    document.getElementById('facturaModalBody').innerHTML = mensaje;
    let modal = new bootstrap.Modal(document.getElementById('facturaModal'));
    modal.show();
}

function facturar() {
    if (productosAgregados.length === 0) {
        mostrarFacturaModal('Agrega al menos un producto para facturar.', 'Advertencia');
        return;
    }

    // Validar datos del cliente al facturar
    const cliente = document.getElementById('cliente').value.trim();
    const tipo_documento = document.getElementById('tipo_documento').value;
    const documento_cliente = document.getElementById('documento_cliente').value.trim();
    const telefono_cliente = document.getElementById('telefono_cliente').value.trim();
    const email_cliente = document.getElementById('email_cliente').value.trim();

    if (!cliente || !tipo_documento || !documento_cliente || !telefono_cliente || !email_cliente) {
        mostrarFacturaModal('Completa todos los datos del cliente para generar la factura.', 'Advertencia');
        return;
    }

    const totalFactura = productosAgregados.reduce((sum, p) => sum + p.total, 0);

    // Modal con input para el pago
    mostrarFacturaModal(
        `<div class="mb-2"><strong>Total a pagar:</strong> <span class="fw-bold text-success">$${totalFactura.toLocaleString('es-CO', { maximumFractionDigits: 0 })}</span></div>
        <div>
            <label for="valorPago" class="form-label">Ingrese el valor entregado por el cliente:</label>
            <input type="text" class="form-control" id="valorPago" placeholder="Ejemplo: 50000">
        </div>
        <div class="mt-2 text-end">
            <button type="button" class="btn btn-primary" onclick="procesarPago()">Procesar pago</button>
        </div>`
    );
}

// Nueva función para procesar el pago desde el modal
function procesarPago() {
    const totalFactura = productosAgregados.reduce((sum, p) => sum + p.total, 0);
    let pago = document.getElementById('valorPago').value;
    if (!pago) {
        mostrarFacturaModal('Debe ingresar el valor entregado.', 'Advertencia');
        return;
    }
    pago = pago.replace(/\./g, '').replace(',', '.');
    pago = parseFloat(pago);
    if (isNaN(pago) || pago < totalFactura) {
        mostrarFacturaModal('El monto ingresado no es válido o es menor al total.', 'Advertencia');
        return;
    }
    const cambio = pago - totalFactura;
    
    mostrarFacturaModal(
        `<div class="mb-2"><strong>Factura generada correctamente.</strong></div>
        <div>Total pagado: <span class="fw-bold text-success">$${pago.toLocaleString('es-CO', { maximumFractionDigits: 0 })}</span></div>
        <div>Cambio a devolver: <span class="fw-bold text-primary">$${cambio.toLocaleString('es-CO', { maximumFractionDigits: 0 })}</span></div>`
    );
    productosAgregados = [];
    renderTablaProductos();

    document.getElementById('cliente').value = '';
    document.getElementById('tipo_documento').value = '';
    document.getElementById('documento_cliente').value = '';
    document.getElementById('telefono_cliente').value = '';
    document.getElementById('email_cliente').value = '';
    const hoy = new Date();
    const yyyy = hoy.getFullYear();
    const mm = String(hoy.getMonth() + 1).padStart(2, '0');
    const dd = String(hoy.getDate()).padStart(2, '0');
    document.getElementById('fecha').value = `${yyyy}-${mm}-${dd}`;
    document.getElementById('producto').value = '';
    document.getElementById('cantidad').value = 1;
    document.getElementById('precio').value = '';
}

document.getElementById('codigo_barra').addEventListener('change', function () {
    const codigo = this.value.trim();
    if (codigo) {
        fetch(`/buscar_producto_barra/?codigo=${codigo}`)
            .then(response => response.json())
            .then(data => {
                if (data.encontrado) {
                    document.getElementById('producto').value = `${data.codigo} - ${data.nombre}`;
                    document.getElementById('precio').value = data.precio;
                } else {
                    mostrarFacturaModal('Producto no encontrado.', 'Advertencia');
                    document.getElementById('producto').value = '';
                    document.getElementById('precio').value = '';
                }
            });
    }
});