from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from ..services import ClienteService
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_gestionar_clientes', raise_exception=True)
def agregar_cliente(request):
    """Vista para agregar nuevos clientes - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_cliente')

    datos_formulario = {}

    if request.method == 'POST':
        try:
            # 🎯 El service maneja la preparación y limpieza de datos
            datos_cliente = ClienteService.preparar_datos_cliente(request.POST)
            
            # Guardar los datos para mantenerlos en el formulario en caso de error
            datos_formulario = datos_cliente.copy()

            # 🎯 El service maneja toda la lógica de creación y validación
            nuevo_cliente = ClienteService.crear_cliente(datos_cliente, request.user)

            messages.success(request, f'Cliente "{nuevo_cliente.nombre_completo}" agregado exitosamente.')
            return redirect('agregar_cliente')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar cliente: {str(e)}')
            messages.error(request, str(e))
            return render(request, 'clientes/agregar_cliente.html', {'form_data': datos_formulario})
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'clientes/agregar_cliente.html', {'form_data': datos_formulario})

    return render(request, 'clientes/agregar_cliente.html', {'form_data': datos_formulario})

@login_required
@permission_required('app_logiStore.can_gestionar_clientes', raise_exception=True)
def listar_clientes(request):
    """Vista para listar clientes - Usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a listar_clientes')
    
    # 🎯 El service maneja la consulta de clientes
    clientes_activos = ClienteService.listar_clientes_activos()
    
    context = {
        'clientes': clientes_activos,
        'total_clientes': clientes_activos.count()
    }
    
    return render(request, 'clientes/listar_clientes.html', context)