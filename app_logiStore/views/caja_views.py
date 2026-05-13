from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from ..models import baseCaja
from ..services import CajaService
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_manage_users', raise_exception=True)
def abrir_caja(request):
    """Vista para abrir caja - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a abrir_caja')
    
    # 🎯 El service verifica si ya tiene caja abierta
    caja_abierta = CajaService.verificar_caja_abierta(request.user)
    
    datos_formulario = {}
    
    if request.method == 'POST':
        logger.info(f'INTENTO - Usuario {request.user.username} intentando abrir caja')
        
        try:
            monto_inicial = request.POST.get('monto_inicial', '0')
            observaciones = request.POST.get('observaciones', '').strip()
            
            # Guardar datos del formulario
            datos_formulario = {
                'monto_inicial': monto_inicial,
                'observaciones': observaciones
            }
            
            # 🎯 El service maneja toda la lógica de apertura
            nueva_caja = CajaService.abrir_caja(monto_inicial, request.user, observaciones)
            
            messages.success(request, f'Caja abierta exitosamente con ${nueva_caja.monto_inicial}')
            return redirect('dashboard_caja')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al abrir caja: {str(e)}')
            messages.error(request, str(e))
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
    
    return render(request, 'caja/abrir_caja.html', {
        'caja_abierta': caja_abierta,
        'form_data': datos_formulario
    })

@login_required
@permission_required('app_logiStore.can_manage_users', raise_exception=True)
def cerrar_caja(request):
    """Vista para cerrar caja - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a cerrar_caja')
    
    # 🎯 El service busca la caja abierta
    caja_abierta = CajaService.verificar_caja_abierta(request.user)
    
    if not caja_abierta:
        logger.warning(f'SIN_CAJA - Usuario {request.user.username} no tiene caja abierta')
        messages.warning(request, 'No tienes una caja abierta.')
        return redirect('abrir_caja')
    
    datos_formulario = {}
    
    if request.method == 'POST':
        logger.info(f'INTENTO - Usuario {request.user.username} intentando cerrar caja ID:{caja_abierta.id}')
        
        try:
            monto_final_fisico = request.POST.get('monto_final_fisico', '0')
            observaciones = request.POST.get('observaciones', '').strip()
            
            # Guardar datos del formulario
            datos_formulario = {
                'monto_final_fisico': monto_final_fisico,
                'observaciones': observaciones
            }
            
            # 🎯 El service maneja toda la lógica de cierre
            diferencia = CajaService.cerrar_caja(caja_abierta, monto_final_fisico, request.user, observaciones)
            
            if diferencia == 0:
                messages.success(request, 'Caja cerrada correctamente sin diferencias')
            else:
                messages.warning(request, f'Caja cerrada con diferencia de ${diferencia}')
            
            return redirect('dashboard_caja')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al cerrar caja: {str(e)}')
            messages.error(request, str(e))
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
    
    return render(request, 'caja/cerrar_caja.html', {
        'caja': caja_abierta,
        'form_data': datos_formulario
    })

@login_required
@permission_required('app_logiStore.can_manage_users', raise_exception=True)
def dashboard_caja(request):
    """Dashboard principal de caja - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a dashboard_caja')
    
    # 🎯 El service maneja todas las consultas
    caja_abierta = CajaService.verificar_caja_abierta(request.user)
    historial_cajas = CajaService.obtener_historial_cajas(request.user, limite=5)
    total_cajas = CajaService.contar_cajas_usuario(request.user)
    
    context = {
        'caja_abierta': caja_abierta,
        'historial_cajas': historial_cajas,
        'total_cajas': total_cajas
    }
    
    return render(request, 'caja/dashboard_caja.html', context)

@login_required
@permission_required('app_logiStore.can_manage_users', raise_exception=True)
def historial_cajas(request):
    """Vista para ver historial completo de cajas - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a historial_cajas')
    
    # 🎯 El service obtiene todas las cajas
    cajas = CajaService.obtener_todas_cajas_usuario(request.user)
    total_cajas = CajaService.contar_cajas_usuario(request.user)
    
    context = {
        'cajas': cajas,
        'total_cajas': total_cajas
    }
    
    return render(request, 'caja/historial_cajas.html', context)