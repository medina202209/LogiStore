"""
Servicios para gestión de usuarios y autenticación
Solo lógica de negocio, sin manejo de requests/responses
"""

from django.core.exceptions import ValidationError
from ..models import Usuarios
import random
import logging

logger = logging.getLogger('app_logiStore')

class AuthService:
    """Servicio para operaciones de autenticación"""
    
    @staticmethod
    def validar_datos_usuario(datos_usuario):
        """
        Validar datos de usuario antes de crear
        EXACTAMENTE la misma lógica que tenías en la view
        """
        nombres = datos_usuario.get('nombres', '').strip()
        apellidos = datos_usuario.get('apellidos', '').strip()
        email = datos_usuario.get('email', '').strip().lower()
        password = datos_usuario.get('password', '')
        confirm_password = datos_usuario.get('confirm_password', '')
        telefono = datos_usuario.get('telefono', '').strip()
        documento = datos_usuario.get('documento', '').strip()
        tipo_documento = datos_usuario.get('tipo_documento', '').strip()
        fecha_nacimiento = datos_usuario.get('fecha_nacimiento', '').strip()
        
        # Validaciones - EXACTAMENTE las mismas que tenías
        if not all([nombres, apellidos, email, password, confirm_password, tipo_documento, documento, telefono]):
            raise ValidationError('Todos los campos son obligatorios.')
        
        if password != confirm_password:
            raise ValidationError('Las contraseñas no coinciden.')

        if len(password) < 8:
            raise ValidationError('La contraseña debe tener al menos 8 caracteres.')

        # Validar documento único
        if Usuarios.objects.filter(documento=documento).exists():
            raise ValidationError('Este documento ya está registrado.')
            
        return True
    
    @staticmethod
    def generar_username(nombres, apellidos, documento):
        """
        Generar username único
        EXACTAMENTE la misma lógica que tenías
        """
        try:
            primera_letra_nombre = nombres.split()[0][0].lower()
            primer_apellido = apellidos.split()[0].lower()
            ultimos_tres_documento = documento[-3:] if len(documento) >= 3 else str(random.randint(100, 999))
            username = primera_letra_nombre + primer_apellido + ultimos_tres_documento
            
            # Asegurar username único
            original_username = username
            counter = 1
            while Usuarios.objects.filter(username=username).exists():
                username = original_username + str(counter)
                counter += 1
                
            return username
            
        except IndexError:
            raise ValidationError('Error en el formato de nombres o apellidos.')
    
    @staticmethod
    def crear_usuario(datos_usuario, usuario_creador):
        """
        Crear nuevo usuario
        EXACTAMENTE la misma lógica que tenías
        """
        # Validar datos
        AuthService.validar_datos_usuario(datos_usuario)
        
        # Generar username
        username = AuthService.generar_username(
            datos_usuario['nombres'],
            datos_usuario['apellidos'], 
            datos_usuario['documento']
        )
        
        # Crear el usuario - MISMA lógica
        user = Usuarios.objects.create_user(
            username=username,
            email=datos_usuario['email'],
            password=datos_usuario['password'],
            first_name=datos_usuario['nombres'],
            last_name=datos_usuario['apellidos'],
            telefono=datos_usuario['telefono'],
            documento=datos_usuario['documento'],
            tipo_documento=datos_usuario['tipo_documento'],
            fecha_nacimiento=datos_usuario['fecha_nacimiento']
        )

        logger.info(f'AuthService - Usuario {usuario_creador.username} creó nuevo usuario: {username}')
        
        return user, username