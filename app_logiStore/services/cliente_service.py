""" Servicios para gestión de clientes """

from django.core.exceptions import ValidationError
from ..models import clientes
import logging

logger = logging.getLogger('app_logiStore')

class ClienteService:
    """Servicio para operaciones de clientes"""
    
    @staticmethod
    def validar_documento_unico(documento):
        """
        Validar que el documento del cliente sea único
        """
        if clientes.objects.filter(documento=documento).exists():
            logger.warning(f'ClienteService DOCUMENTO_DUPLICADO - Documento {documento} ya existe')
            raise ValidationError('Este número de documento ya está registrado.')
        return True
    
    @staticmethod
    def preparar_datos_cliente(datos_form):
        """
        Preparar y limpiar datos del formulario
        EXACTAMENTE la misma lógica que tenías
        """
        return {
            'tipo_documento': datos_form.get('tipo_documento', '').strip(),
            'documento': datos_form.get('documento', '').strip(),
            'nombre_completo': datos_form.get('nombre_completo', '').strip(),
            'email': datos_form.get('email', '').strip().lower(),
            'telefono': datos_form.get('telefono', '').strip(),
            'direccion': datos_form.get('direccion', '').strip()
        }
    
    @staticmethod
    def validar_datos_cliente(datos_cliente):
        """
        Validar datos del cliente antes de crear
        Validaciones adicionales que puedes agregar
        """
        # Validar campos obligatorios
        campos_obligatorios = ['tipo_documento', 'documento', 'nombre_completo', 'email', 'telefono']
        campos_vacios = [campo for campo in campos_obligatorios if not datos_cliente.get(campo)]
        
        if campos_vacios:
            raise ValidationError(f'Los siguientes campos son obligatorios: {", ".join(campos_vacios)}')
        
        # Validar formato de documento (solo números para ciertos tipos)
        if datos_cliente['tipo_documento'] in ['CC', 'TI', 'CE']:
            if not datos_cliente['documento'].isdigit():
                raise ValidationError('Para este tipo de documento solo se permiten números.')
        
        # Validar formato de email básico
        email = datos_cliente['email']
        if email and '@' not in email:
            raise ValidationError('El formato del email no es válido.')
        
        return True
    
    @staticmethod
    def crear_cliente(datos_cliente, usuario_creador):
        """
        Crear nuevo cliente
        EXACTAMENTE la misma lógica que tenías
        """
        # Validar datos
        ClienteService.validar_datos_cliente(datos_cliente)
        
        # Validar documento único
        ClienteService.validar_documento_unico(datos_cliente['documento'])
        
        logger.info(f'ClienteService CREACIÓN - Usuario {usuario_creador.username} '
                   f'intentando crear cliente: {datos_cliente["nombre_completo"]}, Documento: {datos_cliente["documento"]}')
        
        try:
            # Crear cliente - MISMA lógica
            nuevo_cliente = clientes.objects.create(
                tipo_documento=datos_cliente['tipo_documento'],
                documento=int(datos_cliente['documento']),  # Convertir a entero según tu modelo
                nombre_completo=datos_cliente['nombre_completo'],
                email=datos_cliente['email'],
                telefono=datos_cliente['telefono'],
                direccion=datos_cliente['direccion'],
                usuario_creacion=usuario_creador,
                usuario_modificacion=usuario_creador
            )

            logger.info(f'ClienteService EXITO - Usuario {usuario_creador.username} '
                       f'agregó cliente: {datos_cliente["nombre_completo"]}, Documento: {datos_cliente["documento"]}')
            
            return nuevo_cliente
            
        except ValueError as e:
            logger.error(f'ClienteService ERROR_FORMATO - Usuario {usuario_creador.username} '
                        f'error de formato en documento: {datos_cliente["documento"]}')
            raise ValidationError('El número de documento debe contener solo números.')
        except Exception as e:
            logger.error(f'ClienteService ERROR_CRÍTICO - Usuario {usuario_creador.username} '
                        f'error crítico: {str(e)}')
            raise ValidationError(f'Error inesperado al crear cliente: {str(e)}')
    
    @staticmethod
    def buscar_cliente_por_documento(documento):
        """
        Buscar cliente por documento
        Útil para futuras funcionalidades
        """
        try:
            cliente = clientes.objects.get(documento=int(documento))
            logger.info(f'ClienteService ENCONTRADO - Cliente encontrado: {cliente.nombre_completo}')
            return cliente
        except clientes.DoesNotExist:
            logger.warning(f'ClienteService NO_ENCONTRADO - Cliente con documento {documento} no encontrado')
            return None
        except ValueError:
            logger.warning(f'ClienteService FORMATO_INVÁLIDO - Documento {documento} tiene formato inválido')
            return None
    
    @staticmethod
    def listar_clientes_activos(limite=None):
        """
        Listar clientes activos
        Útil para selecciones en formularios
        """
        clientes_query = clientes.objects.filter(estado_cliente=True).order_by('nombre_completo')
        
        if limite:
            clientes_query = clientes_query[:limite]
            
        return clientes_query
    
    @staticmethod
    def actualizar_cliente(cliente_id, datos_cliente, usuario_modificador):
        """
        Actualizar cliente existente
        Para futuras funcionalidades de modificación
        """
        try:
            cliente = clientes.objects.get(id=cliente_id)
            
            # Log estado ANTES
            logger.info(f'ClienteService ANTES - Cliente ID:{cliente.id}, '
                       f'Nombre:{cliente.nombre_completo}, Documento:{cliente.documento}')
            
            # Validar datos
            ClienteService.validar_datos_cliente(datos_cliente)
            
            # Validar documento único (excepto el cliente actual)
            if clientes.objects.filter(documento=int(datos_cliente['documento'])).exclude(id=cliente.id).exists():
                raise ValidationError('Ya existe otro cliente con este número de documento.')
            
            # Actualizar campos
            cliente.tipo_documento = datos_cliente['tipo_documento']
            cliente.documento = int(datos_cliente['documento'])
            cliente.nombre_completo = datos_cliente['nombre_completo']
            cliente.email = datos_cliente['email']
            cliente.telefono = datos_cliente['telefono']
            cliente.direccion = datos_cliente['direccion']
            cliente.usuario_modificacion = usuario_modificador
            
            cliente.save()  # Ejecuta las validaciones del modelo
            
            # Log estado DESPUÉS
            logger.info(f'ClienteService DESPUÉS - Cliente ID:{cliente.id}, '
                       f'Nombre:{cliente.nombre_completo}, Documento:{cliente.documento}')
            
            logger.info(f'ClienteService MODIFICACIÓN_EXITOSA - Usuario {usuario_modificador.username} '
                       f'modificó cliente ID:{cliente.id}')
            
            return cliente
            
        except clientes.DoesNotExist:
            logger.error(f'ClienteService CLIENTE_NO_EXISTE - ID:{cliente_id} no encontrado')
            raise ValidationError('El cliente no existe.')
        except Exception as e:
            logger.error(f'ClienteService ERROR_ACTUALIZACIÓN - Error: {str(e)}')
            raise
    
    @staticmethod
    def cambiar_estado_cliente(cliente_id, nuevo_estado, usuario_modificador):
        """
        Cambiar estado de cliente (activar/desactivar)
        Para futuras funcionalidades
        """
        try:
            cliente = clientes.objects.get(id=cliente_id)
            
            estado_anterior = cliente.estado_cliente
            cliente.estado_cliente = nuevo_estado
            cliente.usuario_modificacion = usuario_modificador
            cliente.save()
            
            accion = "activó" if nuevo_estado else "desactivó"
            logger.info(f'ClienteService ESTADO_CAMBIADO - Usuario {usuario_modificador.username} '
                       f'{accion} cliente: {cliente.nombre_completo}')
            
            return cliente
            
        except clientes.DoesNotExist:
            logger.error(f'ClienteService CLIENTE_NO_EXISTE - ID:{cliente_id} no encontrado')
            raise ValidationError('El cliente no existe.')