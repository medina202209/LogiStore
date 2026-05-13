from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.utils import timezone
from ..services.taxi_service import PropietarioService, TaxiService, ConductorService, EntregaService, GastosTaxiService
import logging

logger = logging.getLogger('app_logiStore')

@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def agregar_propietario(request):
    """Vista para agregar nuevos propietarios - Ahora usando service"""

    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_propietario')

    datos_formulario = {}

    if request.method == 'POST':
        try:
            datos_propietario = {
                'documento': request.POST.get('documento', '').strip(),
                'nombre': request.POST.get('nombre', '').strip(),
                'telefono': request.POST.get('telefono', '').strip(),
            }
            
            # Guardar los datos para mantenerlos en el formulario en caso de error
            datos_formulario = datos_propietario.copy()

            nuevo_propietario = PropietarioService.crear_propietario(datos_propietario, usuario=request.user)

            messages.success(request, f'Propietario "{nuevo_propietario.nombre}" agregado exitosamente.')
            return redirect('agregar_propietario')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar propietario: {str(e)}')
            messages.error(request, str(e))
            return render(request, 'taxi/agregar_propietario.html', {'form_data': datos_formulario})
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'taxi/agregar_propietario.html', {'form_data': datos_formulario})

    return render(request, 'taxi/agregar_propietario.html', {'form_data': datos_formulario})

@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def agregar_taxi(request):
    """Vista para agregar nuevos taxis - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_taxi')

    datos_formulario = {}
    propietarios = PropietarioService.listar_activos()

    if request.method == 'POST':
        try:
            datos_taxi = {
                'placa': request.POST.get('placa', '').strip(),
                'marca': request.POST.get('marca', '').strip(),
                'modelo': request.POST.get('modelo', '').strip(),
                'año': request.POST.get('año', '').strip(),
                'propietario_id': request.POST.get('propietario_id') or None,
            }
            
            # Guardar los datos para mantenerlos en el formulario en caso de error
            datos_formulario = datos_taxi.copy()

            nuevo_taxi = TaxiService.crear_taxi(datos_taxi, usuario=request.user)

            messages.success(request, f'Taxi con placa "{nuevo_taxi.placa}" agregado exitosamente.')
            return redirect('agregar_taxi')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar taxi: {str(e)}')
            messages.error(request, str(e))
            return render(request, 'taxi/agregar_taxi.html', {'form_data': datos_formulario, 'propietarios': propietarios})
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'taxi/agregar_taxi.html', {'form_data': datos_formulario, 'propietarios': propietarios})

    return render(request, 'taxi/agregar_taxi.html', {'form_data': datos_formulario, 'propietarios': propietarios})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def agregar_conductor(request):
    """Vista para agregar nuevos conductores - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_conductor')

    datos_formulario = {}

    if request.method == 'POST':
        try:
            datos_conductor = {
                'documento': request.POST.get('documento', '').strip(),
                'nombre': request.POST.get('nombre', '').strip(),
                'telefono': request.POST.get('telefono', '').strip(),
            }
            
            # Guardar los datos para mantenerlos en el formulario en caso de error
            datos_formulario = datos_conductor.copy()

            nuevo_conductor = ConductorService.crear_conductor(datos_conductor, usuario=request.user)

            messages.success(request, f'Conductor "{nuevo_conductor.nombre}" agregado exitosamente.')
            return redirect('agregar_conductor')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar conductor: {str(e)}')
            messages.error(request, str(e))
            return render(request, 'taxi/agregar_conductor.html', {'form_data': datos_formulario})
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(request, 'taxi/agregar_conductor.html', {'form_data': datos_formulario})

    return render(request, 'taxi/agregar_conductor.html', {'form_data': datos_formulario})

@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def agregar_entregada(request):
    """Vista para agregar nuevas entregas - Ahora usando service"""
    
    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_entrega')

    datos_formulario = {}
    taxis = TaxiService.listar_activos()
    conductores = ConductorService.listar_activos()

    if request.method == 'POST':
        try:
            datos_entrega = {
                'taxi_id': request.POST.get('taxi_id') or None,
                'conductor_id': request.POST.get('conductor_id') or None,
                'valor_entrega': request.POST.get('valor_entrega', '').strip(),
                'fecha_entrega': request.POST.get('fecha_entrega', '').strip(),
            }
            
            # Guardar los datos para mantenerlos en el formulario en caso de error
            datos_formulario = datos_entrega.copy()

            nueva_entrega = EntregaService.crear_entrega(datos_entrega, usuario=request.user)

            messages.success(request, f'Entrega ID {nueva_entrega.id_entrega} agregada exitosamente.')
            return redirect('agregar_entrega')
            
        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar entrega: {str(e)}')
            messages.error(request, str(e))
            return render(
                request,
                'taxi/agregar_entrega.html',
                {'form_data': datos_formulario, 'taxis': taxis, 'conductores': conductores}
            )
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(
                request,
                'taxi/agregar_entrega.html',
                {'form_data': datos_formulario, 'taxis': taxis, 'conductores': conductores}
            )

    return render(
        request,
        'taxi/agregar_entrega.html',
        {'form_data': datos_formulario, 'taxis': taxis, 'conductores': conductores}
    )


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def listar_entregas_ajax(request):
    """API AJAX para listar entregas con búsqueda por fecha"""
    try:
        fecha_filtro = request.GET.get('fecha', None)
        limite = int(request.GET.get('limite', 10))
        
        entregas = EntregaService.listar_entregas_recientes(limite=limite, fecha_filtro=fecha_filtro)
        
        data = []
        for entrega in entregas:
            data.append({
                'id': entrega.id_entrega,
                'taxi': f"{entrega.taxi.marca} {entrega.taxi.modelo} ({entrega.taxi.placa})" if entrega.taxi else 'N/A',
                'conductor': entrega.conductor.nombre if entrega.conductor else 'N/A',
                'valor': f"{entrega.valor_entrega:,.2f}",
                'fecha': timezone.localtime(entrega.fecha_entrega).strftime('%d/%m/%Y %H:%M'),
                'fecha_iso': timezone.localtime(entrega.fecha_entrega).strftime('%Y-%m-%dT%H:%M'),
            })
        
        return JsonResponse({'success': True, 'entregas': data})
    except Exception as e:
        logger.error(f'ERROR_LISTAR_ENTREGAS - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def obtener_entrega_ajax(request, entrega_id):
    """API AJAX para obtener datos de una entrega"""
    try:
        entrega = EntregaService.obtener_entrega(entrega_id)
        
        data = {
            'id': entrega.id_entrega,
            'taxi_id': entrega.taxi_id,
            'conductor_id': entrega.conductor_id,
            'valor_entrega': str(entrega.valor_entrega),
            'fecha_entrega': timezone.localtime(entrega.fecha_entrega).strftime('%Y-%m-%dT%H:%M'),
        }
        
        return JsonResponse({'success': True, 'entrega': data})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_OBTENER_ENTREGA - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al obtener entrega'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def editar_entrega_ajax(request):
    """API AJAX para actualizar una entrega"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'})
    
    try:
        entrega_id = request.POST.get('entrega_id')
        datos_entrega = {
            'taxi_id': request.POST.get('taxi_id') or None,
            'conductor_id': request.POST.get('conductor_id') or None,
            'valor_entrega': request.POST.get('valor_entrega', '').strip(),
            'fecha_entrega': request.POST.get('fecha_entrega', '').strip(),
        }
        
        entrega_actualizada = EntregaService.actualizar_entrega(entrega_id, datos_entrega, usuario=request.user)
        
        logger.info(f'ENTREGA_ACTUALIZADA - Usuario {request.user.username} actualizó entrega {entrega_id}')
        messages.success(request, f'Entrega {entrega_id} actualizada exitosamente.')
        
        return JsonResponse({'success': True, 'message': 'Entrega actualizada correctamente'})
    except ValidationError as e:
        logger.error(f'ERROR_VALIDACIÓN_EDITAR - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_EDITAR_ENTREGA - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al actualizar entrega'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def listar_propietarios_ajax(request):
    """API AJAX para listar propietarios recientes"""
    try:
        propietarios = PropietarioService.listar_recientes(limite=10)

        data = []
        for propietario in propietarios:
            data.append({
                'id': propietario.id,
                'documento': propietario.documento,
                'nombre': propietario.nombre,
                'telefono': propietario.telefono,
            })

        return JsonResponse({'success': True, 'propietarios': data})
    except Exception as e:
        logger.error(f'ERROR_LISTAR_PROPIETARIOS - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def obtener_propietario_ajax(request, propietario_id):
    """API AJAX para obtener datos de un propietario"""
    try:
        propietario = PropietarioService.obtener_por_id(propietario_id)

        data = {
            'id': propietario.id,
            'documento': propietario.documento,
            'nombre': propietario.nombre,
            'telefono': propietario.telefono,
        }

        return JsonResponse({'success': True, 'propietario': data})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_OBTENER_PROPIETARIO - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al obtener propietario'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def editar_propietario_ajax(request):
    """API AJAX para actualizar un propietario"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'})

    try:
        propietario_id = request.POST.get('propietario_id')
        datos_propietario = {
            'documento': request.POST.get('documento', '').strip(),
            'nombre': request.POST.get('nombre', '').strip(),
            'telefono': request.POST.get('telefono', '').strip(),
        }

        PropietarioService.actualizar_ajax(propietario_id, datos_propietario, usuario=request.user)

        logger.info(f'PROPIETARIO_ACTUALIZADO - Usuario {request.user.username} actualizó propietario {propietario_id}')
        messages.success(request, f'Propietario {propietario_id} actualizado exitosamente.')

        return JsonResponse({'success': True, 'message': 'Propietario actualizado correctamente'})
    except ValidationError as e:
        logger.error(f'ERROR_VALIDACIÓN_EDITAR_PROPIETARIO - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_EDITAR_PROPIETARIO - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al actualizar propietario'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def listar_taxis_ajax(request):
    """API AJAX para listar taxis recientes"""
    try:
        taxis = TaxiService.listar_recientes(limite=10)

        data = []
        for taxi in taxis:
            data.append({
                'id': taxi.id,
                'placa': taxi.placa,
                'marca': taxi.marca,
                'modelo': taxi.modelo,
                'año': taxi.año,
                'propietario_id': taxi.propietario_id,
                'propietario_nombre': taxi.propietario.nombre if taxi.propietario else 'N/A',
            })

        return JsonResponse({'success': True, 'taxis': data})
    except Exception as e:
        logger.error(f'ERROR_LISTAR_TAXIS - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def obtener_taxi_ajax(request, taxi_id):
    """API AJAX para obtener datos de un taxi"""
    try:
        taxi = TaxiService.obtener_por_id(taxi_id)

        data = {
            'id': taxi.id,
            'placa': taxi.placa,
            'marca': taxi.marca,
            'modelo': taxi.modelo,
            'año': taxi.año,
            'propietario_id': taxi.propietario_id,
        }

        return JsonResponse({'success': True, 'taxi': data})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_OBTENER_TAXI - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al obtener taxi'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def editar_taxi_ajax(request):
    """API AJAX para actualizar un taxi"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'})

    try:
        taxi_id = request.POST.get('taxi_id')
        datos_taxi = {
            'placa': request.POST.get('placa', '').strip(),
            'marca': request.POST.get('marca', '').strip(),
            'modelo': request.POST.get('modelo', '').strip(),
            'año': request.POST.get('año', '').strip(),
            'propietario_id': request.POST.get('propietario_id') or None,
        }

        TaxiService.actualizar_ajax(taxi_id, datos_taxi, usuario=request.user)

        logger.info(f'TAXI_ACTUALIZADO - Usuario {request.user.username} actualizó taxi {taxi_id}')
        messages.success(request, f'Taxi {taxi_id} actualizado exitosamente.')

        return JsonResponse({'success': True, 'message': 'Taxi actualizado correctamente'})
    except ValidationError as e:
        logger.error(f'ERROR_VALIDACIÓN_EDITAR_TAXI - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_EDITAR_TAXI - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al actualizar taxi'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def listar_conductores_ajax(request):
    """API AJAX para listar conductores recientes"""
    try:
        conductores = ConductorService.listar_recientes(limite=10)

        data = []
        for conductor in conductores:
            data.append({
                'id': conductor.id,
                'documento': conductor.documento,
                'nombre': conductor.nombre,
                'telefono': conductor.telefono,
            })

        return JsonResponse({'success': True, 'conductores': data})
    except Exception as e:
        logger.error(f'ERROR_LISTAR_CONDUCTORES - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def obtener_conductor_ajax(request, conductor_id):
    """API AJAX para obtener datos de un conductor"""
    try:
        conductor = ConductorService.obtener_por_id(conductor_id)

        data = {
            'id': conductor.id,
            'documento': conductor.documento,
            'nombre': conductor.nombre,
            'telefono': conductor.telefono,
        }

        return JsonResponse({'success': True, 'conductor': data})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_OBTENER_CONDUCTOR - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al obtener conductor'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def editar_conductor_ajax(request):
    """API AJAX para actualizar un conductor"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'})

    try:
        conductor_id = request.POST.get('conductor_id')
        datos_conductor = {
            'documento': request.POST.get('documento', '').strip(),
            'nombre': request.POST.get('nombre', '').strip(),
            'telefono': request.POST.get('telefono', '').strip(),
        }

        ConductorService.actualizar_ajax(conductor_id, datos_conductor, usuario=request.user)

        logger.info(f'CONDUCTOR_ACTUALIZADO - Usuario {request.user.username} actualizó conductor {conductor_id}')
        messages.success(request, f'Conductor {conductor_id} actualizado exitosamente.')

        return JsonResponse({'success': True, 'message': 'Conductor actualizado correctamente'})
    except ValidationError as e:
        logger.error(f'ERROR_VALIDACIÓN_EDITAR_CONDUCTOR - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_EDITAR_CONDUCTOR - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al actualizar conductor'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def agregar_gasto_taxi(request):
    """Vista para agregar gastos de taxi"""

    logger.info(f'ACCESO - Usuario {request.user.username} accedió a agregar_gasto_taxi')

    datos_formulario = {}
    taxis = TaxiService.listar_activos()
    categorias_gasto = GastosTaxiService.listar_categorias()

    if request.method == 'POST':
        try:
            datos_gasto = {
                'taxi_id': request.POST.get('taxi_id') or None,
                'categoria_gasto': request.POST.get('categoria_gasto', '').strip(),
                'descripcion_gasto': request.POST.get('descripcion_gasto', '').strip(),
                'valor_gasto': request.POST.get('valor_gasto', '').strip(),
                'fecha_gasto': request.POST.get('fecha_gasto', '').strip(),
            }

            datos_formulario = datos_gasto.copy()

            nuevo_gasto = GastosTaxiService.crear_gasto(datos_gasto, usuario=request.user)

            messages.success(request, f'Gasto ID {nuevo_gasto.id_gasto} agregado exitosamente.')
            return redirect('agregar_gasto_taxi')

        except ValidationError as e:
            logger.error(f'ERROR_VALIDACIÓN - Usuario {request.user.username} error al agregar gasto: {str(e)}')
            messages.error(request, str(e))
            return render(
                request,
                'taxi/agregar_gasto_taxi.html',
                {
                    'form_data': datos_formulario,
                    'taxis': taxis,
                    'categorias_gasto': categorias_gasto,
                }
            )
        except Exception as e:
            logger.error(f'ERROR_CRÍTICO - Usuario {request.user.username} error crítico: {str(e)}')
            messages.error(request, f'Error inesperado: {str(e)}')
            return render(
                request,
                'taxi/agregar_gasto_taxi.html',
                {
                    'form_data': datos_formulario,
                    'taxis': taxis,
                    'categorias_gasto': categorias_gasto,
                }
            )

    return render(
        request,
        'taxi/agregar_gasto_taxi.html',
        {
            'form_data': datos_formulario,
            'taxis': taxis,
            'categorias_gasto': categorias_gasto,
        }
    )


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def listar_gastos_taxi_ajax(request):
    """API AJAX para listar gastos de taxi con filtro por fecha"""
    try:
        fecha_filtro = request.GET.get('fecha', None)
        limite = int(request.GET.get('limite', 10))
        gastos = GastosTaxiService.listar_gastos_recientes(limite=limite, fecha_filtro=fecha_filtro)

        data = []
        for gasto in gastos:
            data.append({
                'id': gasto.id_gasto,
                'taxi': f"{gasto.taxi.marca} {gasto.taxi.modelo} ({gasto.taxi.placa})" if gasto.taxi else 'N/A',
                'categoria_gasto': gasto.get_categoria_gasto_display(),
                'descripcion_gasto': gasto.descripcion_gasto,
                'valor_gasto': f"{gasto.valor_gasto:,.2f}",
                'fecha_gasto': timezone.localtime(gasto.fecha_gasto).strftime('%d/%m/%Y %H:%M'),
                'fecha_gasto_iso': timezone.localtime(gasto.fecha_gasto).strftime('%Y-%m-%dT%H:%M'),
            })

        return JsonResponse({'success': True, 'gastos': data})
    except Exception as e:
        logger.error(f'ERROR_LISTAR_GASTOS_TAXI - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def obtener_gasto_taxi_ajax(request, gasto_id):
    """API AJAX para obtener datos de un gasto"""
    try:
        gasto = GastosTaxiService.obtener_gasto(gasto_id)
        data = {
            'id': gasto.id_gasto,
            'taxi_id': gasto.taxi_id,
            'categoria_gasto': gasto.categoria_gasto,
            'descripcion_gasto': gasto.descripcion_gasto,
            'valor_gasto': str(gasto.valor_gasto),
            'fecha_gasto': timezone.localtime(gasto.fecha_gasto).strftime('%Y-%m-%dT%H:%M'),
        }
        return JsonResponse({'success': True, 'gasto': data})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_OBTENER_GASTO_TAXI - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al obtener gasto'})


@login_required
@permission_required('app_logiStore.can_gestionar_taxi', raise_exception=True)
def editar_gasto_taxi_ajax(request):
    """API AJAX para actualizar un gasto"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'})

    try:
        gasto_id = request.POST.get('gasto_id')
        datos_gasto = {
            'taxi_id': request.POST.get('taxi_id') or None,
            'categoria_gasto': request.POST.get('categoria_gasto', '').strip(),
            'descripcion_gasto': request.POST.get('descripcion_gasto', '').strip(),
            'valor_gasto': request.POST.get('valor_gasto', '').strip(),
            'fecha_gasto': request.POST.get('fecha_gasto', '').strip(),
        }

        GastosTaxiService.actualizar_gasto(gasto_id, datos_gasto, usuario=request.user)

        logger.info(f'GASTO_ACTUALIZADO - Usuario {request.user.username} actualizó gasto {gasto_id}')
        return JsonResponse({'success': True, 'message': 'Gasto actualizado correctamente'})
    except ValidationError as e:
        logger.error(f'ERROR_VALIDACIÓN_EDITAR_GASTO - {str(e)}')
        return JsonResponse({'success': False, 'error': str(e)})
    except Exception as e:
        logger.error(f'ERROR_EDITAR_GASTO - {str(e)}')
        return JsonResponse({'success': False, 'error': 'Error al actualizar gasto'})
