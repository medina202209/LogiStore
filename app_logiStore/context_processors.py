from .models.caja import baseCaja

def mi_primer_context_processor(request):
    """
    Este es mi primer context processor.
    Solo pone una variable llamada 'saludo' en TODAS las plantillas.
    """
    return {
        'saludo': 'Hola desde el context processor!'
    }

def caja_context(request):
    """
    Context processor que proporciona información sobre el estado de la caja
    en TODAS las plantillas automáticamente
    """
    # Si el usuario no está autenticado, retornamos valores por defecto
    if not request.user.is_authenticated:
        return {
            'caja_abierta': None,
            'tiene_caja_abierta': False,
        }
    
    try:
        # Buscar si hay una caja abierta (estado_caja = True y sin fecha de cierre)
        caja_abierta = baseCaja.objects.filter(
            estado_caja=True,
            fecha_cierre__isnull=True
        ).first()
        
        return {
            'caja_abierta': caja_abierta,
            'tiene_caja_abierta': bool(caja_abierta),
        }
    except Exception as e:
        # Si hay algún error, retornamos valores seguros
        return {
            'caja_abierta': None,
            'tiene_caja_abierta': False,
            'saludo': 'Error en context processor',
        }