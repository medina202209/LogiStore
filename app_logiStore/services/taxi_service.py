""" Servicios para gestión de taxis """

from django.core.exceptions import ValidationError
from django.utils import timezone
from ..models import Propietario, Taxi, Conductor, Entrega, GastosTaxi
from decimal import Decimal, InvalidOperation
from datetime import datetime
import logging

logger = logging.getLogger('app_logiStore')


class PropietarioService:
    """Servicio para operaciones de propietarios de taxi"""

    @staticmethod
    def _normalizar_documento(documento):
        documento_str = str(documento).strip()
        if not documento_str:
            raise ValidationError('El documento es obligatorio.')
        if not documento_str.isdigit():
            raise ValidationError('El documento debe contener solo números.')
        return int(documento_str)

    @staticmethod
    def validar_documento_unico(documento, exclude_id=None):
        documento = PropietarioService._normalizar_documento(documento)
        qs = Propietario.objects.filter(documento=documento)
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        if qs.exists():
            logger.warning(f'PropietarioService DOCUMENTO_DUPLICADO - Documento {documento} ya existe')
            raise ValidationError('Este número de documento ya está registrado.')
        return True

    @staticmethod
    def crear_propietario(datos, usuario=None):
        documento = PropietarioService._normalizar_documento(datos.get('documento'))
        logger.info(f'PropietarioService CREACIÓN - Nombre: {datos["nombre"]}, Documento: {documento}')
        try:
            propietario, creado = Propietario.objects.get_or_create(
                documento=documento,
                defaults={
                    'nombre': datos['nombre'],
                    'telefono': datos.get('telefono', ''),
                    'usuario_creacion': usuario,
                    'usuario_modificacion': usuario,
                }
            )
            if not creado and usuario:
                propietario.usuario_modificacion = usuario
                propietario.save(update_fields=['usuario_modificacion'])
            if creado:
                logger.info(f'PropietarioService EXITO - Propietario creado ID:{propietario.id}')
            else:
                logger.info(f'PropietarioService REUTILIZADO - Propietario existente ID:{propietario.id}, Documento:{documento}')
            return propietario
        
        except Exception as e:
            logger.error(f'PropietarioService ERROR - {str(e)}')
            raise ValidationError(f'Error al crear propietario: {str(e)}')

    @staticmethod
    def actualizar_propietario(propietario_id, datos):
        try:
            propietario = Propietario.objects.get(id=propietario_id)
            documento = PropietarioService._normalizar_documento(datos.get('documento'))
            PropietarioService.validar_documento_unico(documento, exclude_id=propietario_id)
            propietario.documento = documento
            propietario.nombre = datos['nombre']
            propietario.telefono = datos.get('telefono', '')
            propietario.save()
            logger.info(f'PropietarioService ACTUALIZADO - ID:{propietario_id}')
            return propietario
        except Propietario.DoesNotExist:
            raise ValidationError('El propietario no existe.')

    @staticmethod
    def cambiar_estado(propietario_id, nuevo_estado):
        try:
            propietario = Propietario.objects.get(id=propietario_id)
            propietario.estado_propietario = nuevo_estado
            propietario.save()
            accion = "activó" if nuevo_estado else "desactivó"
            logger.info(f'PropietarioService ESTADO - Se {accion} propietario ID:{propietario_id}')
            return propietario
        except Propietario.DoesNotExist:
            raise ValidationError('El propietario no existe.')

    @staticmethod
    def listar_activos():
        return Propietario.objects.filter(estado_propietario=True).order_by('nombre')

    @staticmethod
    def buscar_por_documento(documento):
        try:
            documento = PropietarioService._normalizar_documento(documento)
            return Propietario.objects.get(documento=documento)
        except Propietario.DoesNotExist:
            logger.warning(f'PropietarioService NO_ENCONTRADO - Documento {documento}')
            return None

    @staticmethod
    def listar_recientes(limite=10):
        return Propietario.objects.filter(estado_propietario=True).order_by('-fecha_creacion')[:limite]

    @staticmethod
    def obtener_por_id(id):
        try:
            return Propietario.objects.get(id=id)
        except Propietario.DoesNotExist:
            raise ValidationError('El propietario no existe.')

    @staticmethod
    def actualizar_ajax(id, datos, usuario=None):
        try:
            propietario = Propietario.objects.get(id=id)

            if 'documento' in datos:
                documento = PropietarioService._normalizar_documento(datos.get('documento'))
                PropietarioService.validar_documento_unico(documento, exclude_id=id)
                propietario.documento = documento

            if 'nombre' in datos:
                propietario.nombre = datos.get('nombre')

            if 'telefono' in datos:
                propietario.telefono = datos.get('telefono', '')

            if usuario:
                propietario.usuario_modificacion = usuario

            propietario.save()
            logger.info(f'PropietarioService ACTUALIZADO_AJAX - ID:{id}')
            return propietario
        except Propietario.DoesNotExist:
            raise ValidationError('El propietario no existe.')
        except Exception as e:
            logger.error(f'PropietarioService ERROR_ACTUALIZACIÓN_AJAX - {str(e)}')
            raise ValidationError(f'Error al actualizar propietario: {str(e)}')


class TaxiService:
    """Servicio para operaciones de taxis"""

    @staticmethod
    def validar_placa_unica(placa, exclude_id=None):
        qs = Taxi.objects.filter(placa=placa.upper())
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        if qs.exists():
            raise ValidationError('Esta placa ya está registrada.')
        return True

    @staticmethod
    def crear_taxi(datos, usuario=None):
        placa = datos['placa'].upper()
        TaxiService.validar_placa_unica(placa)
        logger.info(f'TaxiService CREACIÓN - Placa: {placa}')
        try:
            taxi = Taxi.objects.create(
                placa=placa,
                marca=datos['marca'],
                modelo=datos['modelo'],
                año=datos['año'],
                propietario_id=datos.get('propietario_id'),
                usuario_creacion=usuario,
                usuario_modificacion=usuario,
            )
            logger.info(f'TaxiService EXITO - Taxi creado ID:{taxi.id}')
            return taxi
        except Exception as e:
            logger.error(f'TaxiService ERROR - {str(e)}')
            raise ValidationError(f'Error al crear taxi: {str(e)}')

    @staticmethod
    def actualizar_taxi(taxi_id, datos):
        try:
            taxi = Taxi.objects.get(id=taxi_id)
            placa = datos['placa'].upper()
            TaxiService.validar_placa_unica(placa, exclude_id=taxi_id)
            taxi.placa = placa
            taxi.marca = datos['marca']
            taxi.modelo = datos['modelo']
            taxi.año = datos['año']
            taxi.propietario_id = datos.get('propietario_id')
            taxi.save()
            logger.info(f'TaxiService ACTUALIZADO - ID:{taxi_id}')
            return taxi
        except Taxi.DoesNotExist:
            raise ValidationError('El taxi no existe.')

    @staticmethod
    def cambiar_estado(taxi_id, nuevo_estado):
        try:
            taxi = Taxi.objects.get(id=taxi_id)
            taxi.estado_taxi = nuevo_estado
            taxi.save()
            accion = "activó" if nuevo_estado else "desactivó"
            logger.info(f'TaxiService ESTADO - Se {accion} taxi ID:{taxi_id}')
            return taxi
        except Taxi.DoesNotExist:
            raise ValidationError('El taxi no existe.')

    @staticmethod
    def listar_activos():
        return Taxi.objects.filter(estado_taxi=True).order_by('placa')

    @staticmethod
    def buscar_por_placa(placa):
        try:
            return Taxi.objects.get(placa=placa.upper())
        except Taxi.DoesNotExist:
            logger.warning(f'TaxiService NO_ENCONTRADO - Placa {placa}')
            return None

    @staticmethod
    def listar_recientes(limite=10):
        return Taxi.objects.filter(estado_taxi=True).order_by('-fecha_creacion')[:limite]

    @staticmethod
    def obtener_por_id(id):
        try:
            return Taxi.objects.get(id=id)
        except Taxi.DoesNotExist:
            raise ValidationError('El taxi no existe.')

    @staticmethod
    def actualizar_ajax(id, datos, usuario=None):
        try:
            taxi = Taxi.objects.get(id=id)

            if 'placa' in datos:
                placa = str(datos.get('placa', '')).strip().upper()
                if not placa:
                    raise ValidationError('La placa es obligatoria.')
                TaxiService.validar_placa_unica(placa, exclude_id=id)
                taxi.placa = placa

            if 'marca' in datos:
                taxi.marca = datos.get('marca')

            if 'modelo' in datos:
                taxi.modelo = datos.get('modelo')

            if 'año' in datos:
                taxi.año = datos.get('año')

            if 'propietario_id' in datos:
                propietario_id = datos.get('propietario_id')
                if not propietario_id:
                    taxi.propietario = None
                else:
                    try:
                        taxi.propietario = Propietario.objects.get(id=propietario_id)
                    except Propietario.DoesNotExist:
                        raise ValidationError('El propietario no existe.')

            if usuario:
                taxi.usuario_modificacion = usuario

            taxi.save()
            logger.info(f'TaxiService ACTUALIZADO_AJAX - ID:{id}')
            return taxi
        except Taxi.DoesNotExist:
            raise ValidationError('El taxi no existe.')
        except Exception as e:
            logger.error(f'TaxiService ERROR_ACTUALIZACIÓN_AJAX - {str(e)}')
            raise ValidationError(f'Error al actualizar taxi: {str(e)}')


class ConductorService:
    """Servicio para operaciones de conductores"""

    @staticmethod
    def _normalizar_documento(documento):
        documento_str = str(documento).strip()
        if not documento_str:
            raise ValidationError('El documento es obligatorio.')
        if not documento_str.isdigit():
            raise ValidationError('El documento debe contener solo números.')
        return int(documento_str)

    @staticmethod
    def validar_documento_unico(documento, exclude_id=None):
        documento = ConductorService._normalizar_documento(documento)
        qs = Conductor.objects.filter(documento=documento)
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        if qs.exists():
            raise ValidationError('Este número de documento ya está registrado.')
        return True

    @staticmethod
    def crear_conductor(datos, usuario=None):
        documento = ConductorService._normalizar_documento(datos.get('documento'))
        ConductorService.validar_documento_unico(documento)
        logger.info(f'ConductorService CREACIÓN - Nombre: {datos["nombre"]}, Documento: {documento}')
        try:
            conductor = Conductor.objects.create(
                documento=documento,
                nombre=datos['nombre'],
                telefono=datos.get('telefono', ''),
                usuario_creacion=usuario,
                usuario_modificacion=usuario,
            )
            logger.info(f'ConductorService EXITO - Conductor creado ID:{conductor.id}')
            return conductor
        except Exception as e:
            logger.error(f'ConductorService ERROR - {str(e)}')
            raise ValidationError(f'Error al crear conductor: {str(e)}')

    @staticmethod
    def actualizar_conductor(conductor_id, datos):
        try:
            conductor = Conductor.objects.get(id=conductor_id)
            documento = ConductorService._normalizar_documento(datos.get('documento'))
            ConductorService.validar_documento_unico(documento, exclude_id=conductor_id)
            conductor.documento = documento
            conductor.nombre = datos['nombre']
            conductor.telefono = datos.get('telefono', '')
            conductor.save()
            logger.info(f'ConductorService ACTUALIZADO - ID:{conductor_id}')
            return conductor
        except Conductor.DoesNotExist:
            raise ValidationError('El conductor no existe.')

    @staticmethod
    def cambiar_estado(conductor_id, nuevo_estado):
        try:
            conductor = Conductor.objects.get(id=conductor_id)
            conductor.estado_conductor = nuevo_estado
            conductor.save()
            accion = "activó" if nuevo_estado else "desactivó"
            logger.info(f'ConductorService ESTADO - Se {accion} conductor ID:{conductor_id}')
            return conductor
        except Conductor.DoesNotExist:
            raise ValidationError('El conductor no existe.')

    @staticmethod
    def listar_activos():
        return Conductor.objects.filter(estado_conductor=True).order_by('nombre')

    @staticmethod
    def buscar_por_documento(documento):
        try:
            documento = ConductorService._normalizar_documento(documento)
            return Conductor.objects.get(documento=documento)
        except Conductor.DoesNotExist:
            logger.warning(f'ConductorService NO_ENCONTRADO - Documento {documento}')
            return None

    @staticmethod
    def listar_recientes(limite=10):
        return Conductor.objects.filter(estado_conductor=True).order_by('-fecha_creacion')[:limite]

    @staticmethod
    def obtener_por_id(id):
        try:
            return Conductor.objects.get(id=id)
        except Conductor.DoesNotExist:
            raise ValidationError('El conductor no existe.')

    @staticmethod
    def actualizar_ajax(id, datos, usuario=None):
        try:
            conductor = Conductor.objects.get(id=id)

            if 'documento' in datos:
                documento = ConductorService._normalizar_documento(datos.get('documento'))
                ConductorService.validar_documento_unico(documento, exclude_id=id)
                conductor.documento = documento

            if 'nombre' in datos:
                conductor.nombre = datos.get('nombre')

            if 'telefono' in datos:
                conductor.telefono = datos.get('telefono', '')

            if usuario:
                conductor.usuario_modificacion = usuario

            conductor.save()
            logger.info(f'ConductorService ACTUALIZADO_AJAX - ID:{id}')
            return conductor
        except Conductor.DoesNotExist:
            raise ValidationError('El conductor no existe.')
        except Exception as e:
            logger.error(f'ConductorService ERROR_ACTUALIZACIÓN_AJAX - {str(e)}')
            raise ValidationError(f'Error al actualizar conductor: {str(e)}')


class EntregaService:
    """Servicio para operaciones de entregas"""

    @staticmethod
    def _normalizar_id(valor, nombre_campo):
        valor_str = str(valor).strip()
        if not valor_str:
            raise ValidationError(f'El campo {nombre_campo} es obligatorio.')
        if not valor_str.isdigit():
            raise ValidationError(f'El campo {nombre_campo} debe ser numérico.')
        return int(valor_str)

    @staticmethod
    def _normalizar_valor_entrega(valor):
        valor_str = str(valor).strip()
        if not valor_str:
            raise ValidationError('El valor de entrega es obligatorio.')
        try:
            valor_decimal = Decimal(valor_str)
        except InvalidOperation:
            raise ValidationError('El valor de entrega debe ser numérico.')
        if valor_decimal <= 0:
            raise ValidationError('El valor de la entrega debe ser mayor a cero.')
        return valor_decimal

    @staticmethod
    def _normalizar_fecha_entrega(fecha_str):
        """Normaliza y valida la fecha de entrega en formato ISO (YYYY-MM-DDTHH:MM)"""
        if not fecha_str:
            raise ValidationError('La fecha de entrega es obligatoria.')
        try:
            # El formato datetime-local envía: YYYY-MM-DDTHH:MM
            fecha = datetime.fromisoformat(fecha_str)
            if timezone.is_naive(fecha):
                fecha = timezone.make_aware(fecha, timezone.get_current_timezone())
            return timezone.localtime(fecha)
        except ValueError:
            raise ValidationError('La fecha de entrega no tiene un formato válido.')

    @staticmethod
    def _validar_entrega_unica_por_dia(conductor_id, taxi_id, fecha_entrega):
        """Valida que no exista otra entrega del mismo conductor y taxi en el mismo día"""
        from django.db.models import Q
        
        # Obtener la fecha sin la hora
        fecha_inicio = fecha_entrega.replace(hour=0, minute=0, second=0, microsecond=0)
        fecha_fin = fecha_entrega.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Verificar si existe una entrega activa del mismo conductor y taxi en el mismo día
        entrega_existente = Entrega.objects.filter(
            Q(conductor_id=conductor_id) &
            Q(taxi_id=taxi_id) &
            Q(fecha_entrega__gte=fecha_inicio) &
            Q(fecha_entrega__lte=fecha_fin) &
            Q(estado_entrega=True)
        ).first()
        
        if entrega_existente:
            nombre_conductor = entrega_existente.conductor.nombre if entrega_existente.conductor else 'desconocido'
            nombre_taxi = f"{entrega_existente.taxi.marca} {entrega_existente.taxi.modelo} ({entrega_existente.taxi.placa})" if entrega_existente.taxi else 'desconocido'
            fecha_existente = entrega_existente.fecha_entrega.strftime('%d/%m/%Y')
            raise ValidationError(
                f'Ya existe una entrega registrada para el conductor {nombre_conductor} en el taxi {nombre_taxi} '
                f'el {fecha_existente}. Debes editar esa entrega si deseas hacer cambios.'
            )

    @staticmethod
    def crear_entrega(datos, usuario=None):
        taxi_id = EntregaService._normalizar_id(datos.get('taxi_id'), 'taxi')
        conductor_id = EntregaService._normalizar_id(datos.get('conductor_id'), 'conductor')
        valor_entrega = EntregaService._normalizar_valor_entrega(datos.get('valor_entrega'))
        fecha_entrega = EntregaService._normalizar_fecha_entrega(datos.get('fecha_entrega'))

        # Validar que no exista otra entrega del mismo conductor y taxi en el mismo día
        EntregaService._validar_entrega_unica_por_dia(conductor_id, taxi_id, fecha_entrega)

        logger.info(f'EntregaService CREACIÓN - Taxi ID:{taxi_id}, '
                    f'Conductor ID:{conductor_id}, Valor:{valor_entrega}, Fecha:{fecha_entrega}')
        try:
            entrega = Entrega.objects.create(
                taxi_id=taxi_id,
                conductor_id=conductor_id,
                valor_entrega=valor_entrega,
                fecha_entrega=fecha_entrega,
                usuario_creacion=usuario,
                usuario_modificacion=usuario,
            )
            logger.info(f'EntregaService EXITO - Entrega creada ID:{entrega.id_entrega}')
            return entrega
        except Exception as e:
            logger.error(f'EntregaService ERROR - {str(e)}')
            raise ValidationError(f'Error al registrar entrega: {str(e)}')

    @staticmethod
    def cambiar_estado(entrega_id, nuevo_estado):
        try:
            entrega = Entrega.objects.get(id_entrega=entrega_id)
            entrega.estado_entrega = nuevo_estado
            entrega.save()
            accion = "activó" if nuevo_estado else "desactivó"
            logger.info(f'EntregaService ESTADO - Se {accion} entrega ID:{entrega_id}')
            return entrega
        except Entrega.DoesNotExist:
            raise ValidationError('La entrega no existe.')

    @staticmethod
    def listar_por_taxi(taxi_id):
        return Entrega.objects.filter(taxi_id=taxi_id).order_by('-fecha_entrega')

    @staticmethod
    def listar_por_conductor(conductor_id):
        return Entrega.objects.filter(conductor_id=conductor_id).order_by('-fecha_entrega')

    @staticmethod
    def listar_activas():
        return Entrega.objects.filter(estado_entrega=True).order_by('-fecha_entrega')

    @staticmethod
    def total_por_conductor(conductor_id):
        from django.db.models import Sum
        resultado = Entrega.objects.filter(
            conductor_id=conductor_id,
            estado_entrega=True
        ).aggregate(total=Sum('valor_entrega'))
        total = resultado['total'] or 0
        logger.info(f'EntregaService TOTAL - Conductor ID:{conductor_id}, Total:{total}')
        return total

    @staticmethod
    def listar_entregas_recientes(limite=10, fecha_filtro=None):
        """Lista las entregas más recientes, opcionalmente filtradas por fecha"""
        from django.db.models import Q
        
        query = Entrega.objects.filter(estado_entrega=True)
        
        if fecha_filtro:
            try:
                fecha_obj = datetime.fromisoformat(fecha_filtro)
                fecha_inicio = fecha_obj.replace(hour=0, minute=0, second=0, microsecond=0)
                fecha_fin = fecha_obj.replace(hour=23, minute=59, second=59, microsecond=999999)
                query = query.filter(
                    Q(fecha_entrega__gte=fecha_inicio) & 
                    Q(fecha_entrega__lte=fecha_fin)
                )
            except ValueError:
                logger.warning(f'EntregaService - Formato de fecha inválido: {fecha_filtro}')
        
        return query.order_by('-fecha_entrega')[:limite]

    @staticmethod
    def obtener_entrega(entrega_id):
        """Obtiene una entrega por ID"""
        try:
            return Entrega.objects.get(id_entrega=entrega_id)
        except Entrega.DoesNotExist:
            raise ValidationError('La entrega no existe.')

    @staticmethod
    def actualizar_entrega(entrega_id, datos, usuario=None):
        """Actualiza una entrega existente"""
        try:
            entrega = Entrega.objects.get(id_entrega=entrega_id)
            
            if 'taxi_id' in datos and datos['taxi_id']:
                taxi_id = EntregaService._normalizar_id(datos.get('taxi_id'), 'taxi')
                entrega.taxi_id = taxi_id
            
            if 'conductor_id' in datos and datos['conductor_id']:
                conductor_id = EntregaService._normalizar_id(datos.get('conductor_id'), 'conductor')
                entrega.conductor_id = conductor_id
            
            if 'valor_entrega' in datos and datos['valor_entrega']:
                valor_entrega = EntregaService._normalizar_valor_entrega(datos.get('valor_entrega'))
                entrega.valor_entrega = valor_entrega
            
            if 'fecha_entrega' in datos and datos['fecha_entrega']:
                fecha_entrega = EntregaService._normalizar_fecha_entrega(datos.get('fecha_entrega'))
                entrega.fecha_entrega = fecha_entrega

            if usuario:
                entrega.usuario_modificacion = usuario
            
            entrega.save()
            logger.info(f'EntregaService ACTUALIZADO - Entrega ID:{entrega_id}')
            return entrega
        except Entrega.DoesNotExist:
            raise ValidationError('La entrega no existe.')
        except Exception as e:
            logger.error(f'EntregaService ERROR_ACTUALIZACIÓN - {str(e)}')
            raise ValidationError(f'Error al actualizar entrega: {str(e)}')


class GastosTaxiService:
    """Servicio para operaciones de gastos de taxi"""

    @staticmethod
    def listar_categorias():
        return GastosTaxi.CATEGORIAS_GASTO

    @staticmethod
    def _normalizar_id(valor, nombre_campo):
        valor_str = str(valor).strip()
        if not valor_str:
            raise ValidationError(f'El campo {nombre_campo} es obligatorio.')
        if not valor_str.isdigit():
            raise ValidationError(f'El campo {nombre_campo} debe ser numérico.')
        return int(valor_str)

    @staticmethod
    def _normalizar_valor_gasto(valor):
        valor_str = str(valor).strip()
        if not valor_str:
            raise ValidationError('El valor del gasto es obligatorio.')
        try:
            valor_decimal = Decimal(valor_str)
        except InvalidOperation:
            raise ValidationError('El valor del gasto debe ser numérico.')
        if valor_decimal <= 0:
            raise ValidationError('El valor del gasto debe ser mayor a cero.')
        return valor_decimal

    @staticmethod
    def _normalizar_fecha_gasto(fecha_str):
        if not fecha_str:
            raise ValidationError('La fecha del gasto es obligatoria.')
        try:
            fecha = datetime.fromisoformat(fecha_str)
            if timezone.is_naive(fecha):
                fecha = timezone.make_aware(fecha, timezone.get_current_timezone())
            return timezone.localtime(fecha)
        except ValueError:
            raise ValidationError('La fecha del gasto no tiene un formato válido.')

    @staticmethod
    def _normalizar_categoria(categoria):
        categoria_valor = str(categoria).strip().upper()
        categorias_validas = [valor for valor, _ in GastosTaxi.CATEGORIAS_GASTO]
        if categoria_valor not in categorias_validas:
            raise ValidationError('La categoría del gasto no es válida.')
        return categoria_valor

    @staticmethod
    def crear_gasto(datos, usuario=None):
        taxi_id = GastosTaxiService._normalizar_id(datos.get('taxi_id'), 'taxi')
        categoria = GastosTaxiService._normalizar_categoria(datos.get('categoria_gasto'))
        descripcion = str(datos.get('descripcion_gasto', '')).strip()
        if not descripcion:
            raise ValidationError('La descripción del gasto es obligatoria.')
        valor_gasto = GastosTaxiService._normalizar_valor_gasto(datos.get('valor_gasto'))
        fecha_gasto = GastosTaxiService._normalizar_fecha_gasto(datos.get('fecha_gasto'))

        try:
            gasto = GastosTaxi.objects.create(
                taxi_id=taxi_id,
                categoria_gasto=categoria,
                descripcion_gasto=descripcion,
                valor_gasto=valor_gasto,
                fecha_gasto=fecha_gasto,
                usuario_creacion=usuario,
                usuario_modificacion=usuario,
            )
            logger.info(f'GastosTaxiService EXITO - Gasto creado ID:{gasto.id_gasto}')
            return gasto
        except Exception as e:
            logger.error(f'GastosTaxiService ERROR - {str(e)}')
            raise ValidationError(f'Error al registrar gasto: {str(e)}')

    @staticmethod
    def listar_gastos_recientes(limite=10, fecha_filtro=None):
        from django.db.models import Q

        query = GastosTaxi.objects.filter(estado_gasto=True)

        if fecha_filtro:
            try:
                fecha_obj = datetime.fromisoformat(fecha_filtro)
                fecha_inicio = fecha_obj.replace(hour=0, minute=0, second=0, microsecond=0)
                fecha_fin = fecha_obj.replace(hour=23, minute=59, second=59, microsecond=999999)
                query = query.filter(
                    Q(fecha_gasto__gte=fecha_inicio) &
                    Q(fecha_gasto__lte=fecha_fin)
                )
            except ValueError:
                logger.warning(f'GastosTaxiService - Formato de fecha inválido: {fecha_filtro}')

        return query.order_by('-fecha_gasto')[:limite]

    @staticmethod
    def obtener_gasto(gasto_id):
        try:
            return GastosTaxi.objects.get(id_gasto=gasto_id)
        except GastosTaxi.DoesNotExist:
            raise ValidationError('El gasto no existe.')

    @staticmethod
    def actualizar_gasto(gasto_id, datos, usuario=None):
        try:
            gasto = GastosTaxi.objects.get(id_gasto=gasto_id)

            if 'taxi_id' in datos and datos['taxi_id']:
                gasto.taxi_id = GastosTaxiService._normalizar_id(datos.get('taxi_id'), 'taxi')

            if 'categoria_gasto' in datos and datos['categoria_gasto']:
                gasto.categoria_gasto = GastosTaxiService._normalizar_categoria(datos.get('categoria_gasto'))

            if 'descripcion_gasto' in datos:
                descripcion = str(datos.get('descripcion_gasto', '')).strip()
                if not descripcion:
                    raise ValidationError('La descripción del gasto es obligatoria.')
                gasto.descripcion_gasto = descripcion

            if 'valor_gasto' in datos and datos['valor_gasto']:
                gasto.valor_gasto = GastosTaxiService._normalizar_valor_gasto(datos.get('valor_gasto'))

            if 'fecha_gasto' in datos and datos['fecha_gasto']:
                gasto.fecha_gasto = GastosTaxiService._normalizar_fecha_gasto(datos.get('fecha_gasto'))

            if usuario:
                gasto.usuario_modificacion = usuario

            gasto.save()
            logger.info(f'GastosTaxiService ACTUALIZADO - Gasto ID:{gasto_id}')
            return gasto
        except GastosTaxi.DoesNotExist:
            raise ValidationError('El gasto no existe.')
        except Exception as e:
            logger.error(f'GastosTaxiService ERROR_ACTUALIZACIÓN - {str(e)}')
            raise ValidationError(f'Error al actualizar gasto: {str(e)}')
