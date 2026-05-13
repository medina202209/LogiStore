"""
Servicios para gestión de caja
"""

from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from ..models import baseCaja
import logging

logger = logging.getLogger('app_logiStore')

class CajaService:
    """Servicio para operaciones de caja"""
    
    @staticmethod
    def verificar_caja_abierta(usuario):
        """
        Verificar si el usuario tiene caja abierta
        EXACTAMENTE la misma lógica que tenías
        """
        caja_abierta = baseCaja.objects.filter(
            usuario_apertura=usuario,
            estado_caja=True,
            fecha_cierre__isnull=True
        ).first()
        
        if caja_abierta:
            logger.info(f'CajaService CAJA_ENCONTRADA - Usuario {usuario.username} tiene caja abierta ID:{caja_abierta.id}')
        else:
            logger.info(f'CajaService SIN_CAJA - Usuario {usuario.username} no tiene caja abierta')
            
        return caja_abierta
    
    @staticmethod
    def validar_datos_apertura(monto_inicial, usuario_apertura):
        """
        Validar datos antes de abrir caja
        EXACTAMENTE la misma lógica que tenías
        """
        # Verificar que no tenga caja abierta
        caja_existente = CajaService.verificar_caja_abierta(usuario_apertura)
        if caja_existente:
            logger.warning(f'CajaService CAJA_EXISTENTE - Usuario {usuario_apertura.username} '
                          f'ya tiene caja abierta ID:{caja_existente.id}')
            raise ValidationError('Ya tienes una caja abierta. Debes cerrarla antes de abrir una nueva.')
        
        # Validar monto inicial
        if monto_inicial < 0:
            logger.warning(f'CajaService MONTO_NEGATIVO - Usuario {usuario_apertura.username} '
                          f'intentó abrir caja con monto negativo: ${monto_inicial}')
            raise ValidationError('El monto inicial no puede ser negativo.')
        
        return True
    
    @staticmethod
    def abrir_caja(monto_inicial, usuario_apertura, observaciones=None):
        """
        Abrir nueva caja
        EXACTAMENTE la misma lógica que tenías
        """
        logger.info(f'CajaService INTENTO - Usuario {usuario_apertura.username} intentando abrir caja')
        
        # Convertir a Decimal si viene como string
        if isinstance(monto_inicial, str):
            monto_inicial = Decimal(monto_inicial)
        
        # Validar datos
        CajaService.validar_datos_apertura(monto_inicial, usuario_apertura)
        
        # Crear nueva caja - MISMA lógica
        nueva_caja = baseCaja.objects.create(
            monto_inicial=monto_inicial,
            usuario_apertura=usuario_apertura,
            estado_caja=True
        )
        
        logger.info(f'CajaService EXITO - Usuario {usuario_apertura.username} '
                   f'abrió caja ID:{nueva_caja.id} con monto ${monto_inicial}')
        
        return nueva_caja
    
    @staticmethod
    def validar_datos_cierre(caja, monto_final_fisico, usuario_cierre):
        """
        Validar datos antes de cerrar caja
        """
        # Verificar que la caja existe y está abierta
        if not caja:
            raise ValidationError('No se encontró la caja especificada.')
        
        if not caja.estado_caja:
            raise ValidationError('La caja ya está cerrada.')
        
        if caja.fecha_cierre:
            raise ValidationError('La caja ya tiene fecha de cierre.')
        
        # Validar monto final
        if monto_final_fisico < 0:
            logger.warning(f'CajaService MONTO_FINAL_NEGATIVO - Usuario {usuario_cierre.username} '
                          f'intentó cerrar caja con monto negativo: ${monto_final_fisico}')
            raise ValidationError('El monto final no puede ser negativo.')
        
        return True
    
    @staticmethod
    def cerrar_caja(caja, monto_final_fisico, usuario_cierre, observaciones=None):
        """
        Cerrar caja existente
        EXACTAMENTE la misma lógica que tenías
        """
        logger.info(f'CajaService INTENTO - Usuario {usuario_cierre.username} '
                   f'intentando cerrar caja ID:{caja.id}')
        
        # Convertir a Decimal si viene como string
        if isinstance(monto_final_fisico, str):
            monto_final_fisico = Decimal(monto_final_fisico)
        
        # Validar datos
        CajaService.validar_datos_cierre(caja, monto_final_fisico, usuario_cierre)
        
        # Log estado ANTES del cierre - MISMA lógica
        logger.info(f'CajaService ANTES - Caja ID:{caja.id}, Monto_inicial:{caja.monto_inicial}, '
                   f'Estado:{caja.estado_caja}')
        
        # Actualizar caja - MISMA lógica
        caja.fecha_cierre = timezone.now()
        caja.usuario_cierre = usuario_cierre
        caja.estado_caja = False
        
        # Calcular diferencia (por ahora solo con monto inicial)
        # En el futuro aquí se pueden agregar ingresos y egresos
        diferencia = monto_final_fisico - caja.monto_inicial
        
        caja.save()
        
        # Log estado DESPUÉS del cierre - MISMA lógica
        logger.info(f'CajaService DESPUÉS - Caja ID:{caja.id}, Cerrada:{caja.fecha_cierre}, '
                   f'Usuario_cierre:{caja.usuario_cierre}, Diferencia:${diferencia}')
        
        logger.info(f'CajaService EXITO - Usuario {usuario_cierre.username} cerró caja ID:{caja.id}')
        
        return diferencia
    
    @staticmethod
    def obtener_historial_cajas(usuario, limite=5):
        """
        Obtener historial de cajas del usuario
        EXACTAMENTE la misma lógica que tenías
        """
        logger.info(f'CajaService HISTORIAL - Obteniendo historial para usuario {usuario.username}')
        
        return baseCaja.objects.filter(
            usuario_apertura=usuario
        ).order_by('-fecha_apertura')[:limite]
    
    @staticmethod
    def contar_cajas_usuario(usuario):
        """
        Contar total de cajas del usuario
        EXACTAMENTE la misma lógica que tenías
        """
        total = baseCaja.objects.filter(usuario_apertura=usuario).count()
        logger.info(f'CajaService CONTEO - Usuario {usuario.username} tiene {total} cajas')
        return total
    
    @staticmethod
    def obtener_todas_cajas_usuario(usuario):
        """
        Obtener todas las cajas del usuario para historial completo
        """
        logger.info(f'CajaService HISTORIAL_COMPLETO - Obteniendo todas las cajas para usuario {usuario.username}')
        
        return baseCaja.objects.filter(
            usuario_apertura=usuario
        ).order_by('-fecha_apertura')
    
    @staticmethod
    def calcular_estadisticas_caja(caja):
        """
        Calcular estadísticas de una caja
        Para futuras funcionalidades
        """
        if not caja:
            return None
        
        # Tiempo que estuvo/está abierta
        if caja.fecha_cierre:
            tiempo_abierta = caja.fecha_cierre - caja.fecha_apertura
        else:
            tiempo_abierta = timezone.now() - caja.fecha_apertura
        
        estadisticas = {
            'tiempo_abierta': tiempo_abierta,
            'tiempo_abierta_horas': round(tiempo_abierta.total_seconds() / 3600, 2),
            'monto_inicial': caja.monto_inicial,
            'estado': 'Abierta' if caja.estado_caja else 'Cerrada',
            'diferencia': None
        }
        
        # Si está cerrada, calcular diferencia
        if not caja.estado_caja and hasattr(caja, 'monto_final_fisico'):
            estadisticas['diferencia'] = getattr(caja, 'monto_final_fisico', 0) - caja.monto_inicial
        
        return estadisticas
    
    @staticmethod
    def validar_permisos_caja(usuario, operacion='abrir'):
        """
        Validar permisos para operaciones de caja
        Para futuras mejoras de seguridad
        """
        if operacion == 'abrir':
            if not usuario.has_perm('app_logiStore.can_abrir_caja'):
                raise ValidationError('No tienes permisos para abrir caja.')
        elif operacion == 'cerrar':
            if not usuario.has_perm('app_logiStore.can_cerrar_caja'):
                raise ValidationError('No tienes permisos para cerrar caja.')
        elif operacion == 'gestionar':
            if not usuario.has_perm('app_logiStore.can_gestionar_caja'):
                raise ValidationError('No tienes permisos para gestionar caja.')
        
        return True
    
    @staticmethod
    def obtener_resumen_dia(usuario, fecha=None):
        """
        Obtener resumen de cajas del día
        Para reportes futuros
        """
        if not fecha:
            fecha = timezone.now().date()
        
        cajas_dia = baseCaja.objects.filter(
            usuario_apertura=usuario,
            fecha_apertura__date=fecha
        )
        
        resumen = {
            'fecha': fecha,
            'total_cajas': cajas_dia.count(),
            'cajas_abiertas': cajas_dia.filter(estado_caja=True).count(),
            'cajas_cerradas': cajas_dia.filter(estado_caja=False).count(),
            'monto_total_inicial': sum(caja.monto_inicial for caja in cajas_dia),
        }
        
        logger.info(f'CajaService RESUMEN_DÍA - Usuario {usuario.username}, '
                   f'Fecha: {fecha}, Cajas: {resumen["total_cajas"]}')
        
        return resumen