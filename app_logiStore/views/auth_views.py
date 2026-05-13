from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from ..services import AuthService
import logging

# Configuración del logger
logger = logging.getLogger('app_logiStore')


@login_required
def inicio(request):
    """Vista de inicio: redirige al módulo según los permisos del usuario"""
    user = request.user
    logger.info(f'INICIO - Usuario {user.username} en vista de inicio, redirigiendo según permisos')

    if user.is_superuser or user.has_perm('app_logiStore.can_facturar'):
        return redirect('logiStore')
    elif user.has_perm('app_logiStore.can_gestionar_taxi'):
        return redirect('agregar_entrega')
    elif user.has_perm('app_logiStore.can_gestionar_caja') or \
         user.has_perm('app_logiStore.can_abrir_caja') or \
         user.has_perm('app_logiStore.can_cerrar_caja'):
        return redirect('dashboard_caja')
    elif user.has_perm('app_logiStore.can_agregar_productos') or \
         user.has_perm('app_logiStore.can_manage_inventory'):
        return redirect('agregar_producto')
    elif user.has_perm('app_logiStore.can_gestionar_clientes') or \
         user.has_perm('app_logiStore.can_agregar_clientes'):
        return redirect('agregar_cliente')
    elif user.has_perm('app_logiStore.can_manage_users'):
        return redirect('agregar_usuario')
    else:
        logger.warning(f'INICIO - Usuario {user.username} sin permisos asignados')
        return render(request, 'auth/sin_permisos.html')


def login(request):
    """Vista para login de usuarios"""
    logger.info(f'login_view - Acceso a la vista de login')

    if request.method == "POST":
        logger.info(f'login_view - Intento de login')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Autenticar usuario
        user = authenticate(request, username=username, password=password)
        logger.info(f'login_view - Autenticación para usuario: {username}')
        
        if user is not None:
            if user.is_active:
                auth_login(request, user)
                logger.info(f'login_view - Login exitoso para usuario: {username}')
                return redirect('inicio')
            else:
                logger.warning(f'login_view - Usuario {username} inactivo.')
                messages.error(request, 'El usuario está inactivo.')
        else:
            logger.warning(f'login_view - Fallo de login para usuario: {username}')
            messages.error(request, 'Usuario o contraseña incorrectos.')
    
    return render(request, 'auth/login.html')

def logout_view(request):
    """Vista para logout de usuarios"""
    logger.info(f'logout_view - Usuario {request.user.username} cerrando sesión')
    username = request.user.username if request.user.is_authenticated else 'Usuario'
    logger.info(f'logout_view - Sesión cerrada para usuario: {username}')
    logout(request)
    logger.info(f'logout_view - Sesión cerrada para usuario: {username} exitosamente')
    messages.success(request, f'¡Hasta luego, {username}! Sesión cerrada correctamente.')
    return redirect('login')

@login_required
@permission_required('app_logiStore.can_manage_users', raise_exception=True)
def agregar_usuario(request):

    """Vista para agregar nuevos usuarios - Ahora usando service"""

    logger.info(f'agregar_usuario - Usuario {request.user.username} accedió a agregar_usuario')

    Datos_Formulario = {}

    if request.method == "POST":
        logger.info(f'agregar_usuario - Usuario {request.user.username} intentando crear nuevo usuario')

        # Preparar datos del formulario
        datos_usuario = {
            'nombres': request.POST.get('nombres', '').strip(),
            'apellidos': request.POST.get('apellidos', '').strip(),
            'email': request.POST.get('email', '').strip().lower(),
            'password': request.POST.get('password', ''),
            'confirm_password': request.POST.get('confirm_password'),
            'telefono': request.POST.get('telefono', '').strip(),
            'documento': request.POST.get('documento', '').strip(),
            'tipo_documento': request.POST.get('tipo_documento', '').strip(),
            'fecha_nacimiento': request.POST.get('fecha_nacimiento', '').strip()
        }
        
        # Guardar los datos para mantenerlos en el formulario en caso de error
        Datos_Formulario = datos_usuario.copy()

        try:
            
            # 🎯 AQUÍ ESTÁ LA MAGIA: Toda la lógica ahora está en el service
            user, username = AuthService.crear_usuario(datos_usuario, request.user)
            
            messages.success(request, f'Usuario creado es: {username} Recuerda gestionar los permisos.')
            return render(request, 'usuarios/agregar_usuario.html', {'form_data': Datos_Formulario})

        except ValidationError as e:
            logger.error(f'agregar_usuario - Error al crear usuario por {request.user.username}: {str(e)}')
            messages.error(request, str(e))
            return render(request, 'usuarios/agregar_usuario.html', {'form_data': Datos_Formulario})
        except Exception as e:
            logger.error(f'agregar_usuario - Error inesperado por {request.user.username}: {str(e)}')
            messages.error(request, f'Error al crear el usuario: {str(e)}')
            return render(request, 'usuarios/agregar_usuario.html', {'form_data': Datos_Formulario})

    return render(request, 'usuarios/agregar_usuario.html', {'form_data': Datos_Formulario})