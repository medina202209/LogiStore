from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from ..models import Categoria
from ..services import CategoriaService
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_manage_categories', raise_exception=True)
def agregar_categoria(request):
    """Vista para agregar nuevas categorías - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_categoria')

    if request.method == 'POST':
        nombre_categoria = request.POST.get('nombre', '').strip()

        try:
            # 🎯 El service maneja toda la lógica de creación
            nueva_categoria = CategoriaService.crear_categoria(nombre_categoria, request.user)
            
            messages.success(request, f'Categoría "{nueva_categoria.nombre}" agregada exitosamente.')
            return redirect('agregar_categoria')

        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar categoría: {str(e)}')
            messages.error(request, f'Error al agregar categoría: {str(e)}')
            return render(request, 'categorias/agregar_categoria.html')
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'categorias/agregar_categoria.html')

    return render(request, 'categorias/agregar_categoria.html')

@login_required
@permission_required('app_logiStore.can_manage_categories', raise_exception=True)
def modificar_categoria(request):
    """Vista para modificar categorías existentes - Ahora usando service"""
    
    categoria = None
    nombre_categoria = ''
    form_data = {}

    logger.info(f'ACCESO - Usuario {request.user.username} accedió a modificar_categoria')
    
    # Si es GET con búsqueda de categoría
    if request.method == "GET" and request.GET.get('nombre_categoria'):
        nombre_categoria = request.GET.get('nombre_categoria', '').strip()

        # Solo buscar si no está vacío
        if nombre_categoria:
            try:
                # 🎯 El service maneja toda la lógica de búsqueda flexible
                resultado = CategoriaService.buscar_categorias(nombre_categoria, request.user)
                
                if resultado['tipo'] == 'encontrada':
                    categoria = resultado['categoria']
                elif resultado['tipo'] == 'multiples':
                    messages.warning(request, resultado['mensaje'])
                else:  # no_encontrada
                    messages.error(request, resultado['mensaje'])

            except ValidationError as e:
                logger.error(f'ERROR_BÚSQUEDA - Usuario {request.user.username} '
                           f'error al buscar "{nombre_categoria}": {str(e)}')
                messages.error(request, str(e))
            except Exception as e:
                logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} '
                           f'error crítico en búsqueda: {str(e)}')
                messages.error(request, f'Error en la búsqueda: {str(e)}')

    # Si es POST para actualizar
    elif request.method == "POST":
        try:
            categoria_id = request.POST.get('categoria_id')
            nuevo_nombre = request.POST.get('nombre', '').strip()
            nuevo_estado = request.POST.get('activo') == 'on'

            # Guardar datos para el formulario
            form_data = {
                'nombre': nuevo_nombre,
                'activo': 'on' if nuevo_estado else ''
            }

            # 🎯 El service maneja toda la lógica de actualización
            categoria_actualizada = CategoriaService.actualizar_categoria(
                categoria_id, nuevo_nombre, nuevo_estado, request.user
            )

            messages.success(request, f'Categoría "{categoria_actualizada.nombre}" actualizada exitosamente')
            return redirect('modificar_categoria')

        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} '
                        f'error de validación: {str(e)}')
            messages.error(request, str(e))
            
            # Intentar recuperar la categoría para mostrar el formulario
            try:
                if categoria_id:
                    categoria = Categoria.objects.get(id=categoria_id)
            except:
                pass
                
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} '
                        f'error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')

    return render(request, 'categorias/modificar_categoria.html', {
        'categoria': categoria,
        'nombre_categoria': nombre_categoria,
        'form_data': form_data,
        'user': request.user
    })