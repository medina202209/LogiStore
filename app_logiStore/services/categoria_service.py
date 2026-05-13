"""
Servicios para gestión de categorías
"""

from django.core.exceptions import ValidationError
from ..models import Categoria
import logging

logger = logging.getLogger('app_logiStore')

class CategoriaService:
    """Servicio para operaciones de categorías"""
    
    @staticmethod
    def crear_categoria(nombre_categoria, usuario_creador):
        """
        Crear nueva categoría

        """
        nombre_categoria = nombre_categoria.strip().upper()
        
        logger.info(f'CategoriaService CREACIÓN - Usuario {usuario_creador.username} intentó agregar categoría: {nombre_categoria}')
        
        nueva_categoria = Categoria(nombre=nombre_categoria)
        nueva_categoria.save()  # Aquí se ejecuta la validación del modelo
        
        logger.info(f'CategoriaService EXITO - Usuario {usuario_creador.username} agregó categoría: {nombre_categoria} exitosamente')
        
        return nueva_categoria
    
    @staticmethod
    def buscar_categorias(nombre_busqueda, usuario_buscador):
        """
        Buscar categorías por nombre con lógica flexible
        EXACTAMENTE la misma lógica que tenías
        """
        nombre_busqueda = nombre_busqueda.strip().upper()
        
        # Validar que no esté vacío
        if not nombre_busqueda:
            logger.warning(f'CategoriaService BÚSQUEDA_VACÍA - Usuario {usuario_buscador.username} '
                         f'intentó buscar con nombre vacío')
            raise ValidationError('Debe ingresar un nombre de categoría para buscar')
        
        logger.info(f'CategoriaService BÚSQUEDA - Usuario {usuario_buscador.username} buscando categoría: {nombre_busqueda}')
        
        # BÚSQUEDA PARCIAL FLEXIBLE - MISMA lógica que tenías
        categorias_encontradas = Categoria.objects.filter(nombre__icontains=nombre_busqueda)
        
        if categorias_encontradas.count() == 1:
            # Una sola coincidencia - la selecciona automáticamente
            categoria = categorias_encontradas.first()
            logger.info(f'CategoriaService CATEGORÍA_ENCONTRADA - ID:{categoria.id}, Nombre:{categoria.nombre}, '
                       f'Estado:{categoria.estado_categoria}')
            return {
                'categoria': categoria,
                'mensaje': None,
                'tipo': 'encontrada'
            }
            
        elif categorias_encontradas.count() > 1:
            # Múltiples coincidencias - mostrar opciones al usuario
            nombres_encontrados = [cat.nombre for cat in categorias_encontradas]
            logger.warning(f'CategoriaService MÚLTIPLES_CATEGORÍAS - Usuario {usuario_buscador.username} '
                          f'búsqueda "{nombre_busqueda}" encontró: {nombres_encontrados}')
            mensaje = f'Se encontraron múltiples categorías con "{nombre_busqueda}": {", ".join(nombres_encontrados)}. Sea más específico en su búsqueda.'
            return {
                'categoria': None,
                'mensaje': mensaje,
                'tipo': 'multiples'
            }
            
        else:
            # Ninguna coincidencia
            logger.warning(f'CategoriaService CATEGORÍA_NO_ENCONTRADA - Usuario {usuario_buscador.username} '
                          f'buscó categoría inexistente: "{nombre_busqueda}"')
            mensaje = f'No se encontró ninguna categoría que contenga "{nombre_busqueda}"'
            return {
                'categoria': None,
                'mensaje': mensaje,
                'tipo': 'no_encontrada'
            }
    
    @staticmethod
    def validar_datos_actualizacion(categoria_id, nuevo_nombre):
        """
        Validar datos antes de actualizar
        EXACTAMENTE la misma lógica que tenías
        """
        # Validar que el ID sea válido
        if not categoria_id:
            raise ValidationError('ID de categoría no válido')
        
        # Obtener la categoría
        try:
            categoria = Categoria.objects.get(id=categoria_id)
        except Categoria.DoesNotExist:
            raise ValidationError('La categoría no existe')
        
        # Validar nombre
        nuevo_nombre = nuevo_nombre.strip().upper()
        if not nuevo_nombre:
            raise ValidationError('El nombre de la categoría no puede estar vacío')
        
        # Verificar nombre único (excepto la categoría actual)
        if Categoria.objects.filter(nombre__iexact=nuevo_nombre).exclude(id=categoria.id).exists():
            raise ValidationError(f'Ya existe otra categoría con el nombre "{nuevo_nombre}"')
        
        return categoria, nuevo_nombre
    
    @staticmethod
    def actualizar_categoria(categoria_id, nuevo_nombre, nuevo_estado, usuario_modificador):
        """
        Actualizar categoría existente
        EXACTAMENTE la misma lógica que tenías
        """
        logger.info(f'CategoriaService MODIFICACIÓN_INICIO - Usuario {usuario_modificador.username} '
                   f'iniciando modificación de categoría')
        
        # Validar datos
        categoria, nuevo_nombre_validado = CategoriaService.validar_datos_actualizacion(categoria_id, nuevo_nombre)
        
        # Log estado ANTES del cambio - MISMA lógica
        logger.info(f'CategoriaService ANTES - Categoría ID:{categoria.id}, Nombre:{categoria.nombre}, '
                   f'Estado:{categoria.estado_categoria}')
        
        # Actualizar categoría - MISMA lógica
        categoria.nombre = nuevo_nombre_validado
        categoria.estado_categoria = nuevo_estado
        categoria.save()  # Aquí se ejecuta la validación del modelo

        # Log estado DESPUÉS del cambio - MISMA lógica
        logger.info(f'CategoriaService DESPUÉS - Categoría ID:{categoria.id}, Nombre:{categoria.nombre}, '
                   f'Estado:{categoria.estado_categoria}')

        logger.info(f'CategoriaService MODIFICACIÓN_EXITOSA - Usuario {usuario_modificador.username} '
                   f'modificó categoría ID:{categoria.id} exitosamente')
        
        return categoria