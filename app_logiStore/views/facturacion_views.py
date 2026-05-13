from django.shortcuts import render
from django.contrib.auth.decorators import login_required, permission_required
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_facturar', raise_exception=True)
def facturacion(request):
    """Vista principal de facturación"""
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a facturación')
    return render(request, 'facturacion/facturacion.html')