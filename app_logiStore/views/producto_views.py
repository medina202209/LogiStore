from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from ..models import Inventario
from ..services import ProductoService
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_agregar_productos', raise_exception=True)
def agregar_producto(request):
    """Vista para agregar productos al inventario - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_producto')

    # Obtener datos para formularios usando el service
    datos_form = ProductoService.obtener_datos_formulario()
    categorias = datos_form['categorias']
    unidades_medida = datos_form['unidades_medida']
    
    # Inicializar datos del formulario
    Datos_formulario = {}

    if request.method == "POST":
        logger.info(f'INTENTO - Usuario {request.user.username} intentando agregar producto')

        try:
            # 🎯 El service maneja toda la lógica de preparación y validación
            datos_producto = ProductoService.preparar_datos_producto(request.POST)
            
            # Guardar datos para mantenerlos en el formulario
            Datos_formulario = datos_producto.copy()

            # 🎯 El service maneja toda la lógica de creación
            producto = ProductoService.crear_producto(datos_producto, request.user)

            messages.success(request, f'Producto "{datos_producto["nombre"]}" agregado exitosamente.')
            return redirect('agregar_producto')

        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} '
                         f'error al agregar producto código: {datos_producto.get("codigo", "N/A")}, Error: {str(e)}')
            messages.warning(request, f'Error al agregar el producto: {str(e)}')
            return render(request, 'productos/agregar_producto.html', {
                'form_data': Datos_formulario,
                'categorias': categorias,
                'unidades_medida': unidades_medida
            })
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'productos/agregar_producto.html', {
                'form_data': Datos_formulario,
                'categorias': categorias,
                'unidades_medida': unidades_medida
            })
        
    return render(request, 'productos/agregar_producto.html', {
        'categorias': categorias,
        'unidades_medida': unidades_medida,
        'form_data': Datos_formulario
    })

@login_required
@permission_required('app_logiStore.can_modificar_productos', raise_exception=True)
def modificar_producto(request):
    """Vista para modificar productos existentes - Ahora usando service"""
    
    producto = None
    codigo_buscar = ''
    Datos_formulario = {}
    
    # Obtener datos para formularios
    datos_form = ProductoService.obtener_datos_formulario()
    categorias = datos_form['categorias']
    unidades_medida = datos_form['unidades_medida']

    logger.info(f'ACCESO - Usuario {request.user.username} accedió a modificar_producto')
    
    # Si es GET con código de búsqueda
    if request.method == "GET" and request.GET.get('codigo'):
        codigo_buscar = request.GET.get('codigo', '').strip().upper()
        logger.info(f'BÚSQUEDA - Usuario {request.user.username} buscando producto código: {codigo_buscar}')

        # 🎯 El service maneja la búsqueda
        producto = ProductoService.buscar_producto_por_codigo(codigo_buscar)
        
        if not producto:
            messages.error(request, f'No se encontró producto con código "{codigo_buscar}"')

    # Si es POST para actualizar
    elif request.method == "POST":
        logger.info(f'MODIFICACIÓN_INICIO - Usuario {request.user.username} iniciando modificación')
        
        try:
            producto_id = request.POST.get('producto_id')
            producto = Inventario.objects.get(id=producto_id)

            # 🎯 El service maneja la preparación de datos
            datos_producto = ProductoService.preparar_datos_producto(request.POST)
            Datos_formulario = datos_producto.copy()
            
            # 🎯 El service maneja toda la lógica de actualización
            producto_actualizado = ProductoService.actualizar_producto(producto, datos_producto, request.user)

            messages.success(request, f'Producto "{Datos_formulario["nombre"]}" actualizado exitosamente.')
            return redirect('modificar_producto')

        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} '
                        f'error en producto ID:{producto_id}, Error: {str(e)}')
            messages.warning(request, f'Error al actualizar el producto: {str(e)}')
            return render(request, 'productos/modificar_producto.html', {
                'producto': producto,
                'codigo_buscar': codigo_buscar,
                'categorias': categorias,
                'unidades_medida': unidades_medida,
                'form_data': Datos_formulario,
                'user': request.user
            })

        except Inventario.DoesNotExist:
            logger.error(f'PRODUCTO_NO_EXISTE - Usuario {request.user.username} '
                        f'intentó modificar producto inexistente ID:{producto_id}')
            messages.error(request, 'El producto no existe.')
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error al actualizar: {str(e)}')
    
    return render(request, 'productos/modificar_producto.html', {
        'producto': producto,
        'codigo_buscar': codigo_buscar,
        'categorias': categorias,
        'unidades_medida': unidades_medida,
        'form_data': Datos_formulario,
        'user': request.user 
    })