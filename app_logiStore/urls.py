from django.urls import path, include
from . import views

urlpatterns = [
    # PÁGINA PRINCIPAL
    # ============================================================================
    path('inicio/', views.inicio, name='inicio'),
    path('logiStore/', views.facturacion, name='logiStore'),

    # AUTENTICACIÓN
    # ============================================================================
    path('accounts/', include('django.contrib.auth.urls')),
    path('login/', views.login, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # GESTIÓN DE USUARIOS
    # ============================================================================
    path("agregar_usuario/", views.agregar_usuario, name="agregar_usuario"),

    # GESTIÓN DE PRODUCTOS
    # ============================================================================
    path("agregar_producto/", views.agregar_producto, name="agregar_producto"),
    path('modificar_producto/', views.modificar_producto, name='modificar_producto'),

    # GESTIÓN DE CATEGORÍAS
    # ============================================================================
    path("agregar_categoria/", views.agregar_categoria, name="agregar_categoria"),
    path('modificar_categoria/', views.modificar_categoria, name='modificar_categoria'),

    # GESTIÓN DE CLIENTES
    # ============================================================================
    path("agregar_cliente/", views.agregar_cliente, name="agregar_cliente"),
    path("listar_clientes/", views.listar_clientes, name="listar_clientes"),

    # GESTIÓN DE CAJA
    # ============================================================================
    path('dashboard_caja/', views.dashboard_caja, name='dashboard_caja'),
    path('abrir_caja/', views.abrir_caja, name='abrir_caja'),
    path('cerrar_caja/', views.cerrar_caja, name='cerrar_caja'),

    # GESTIÓN DE tAXI
    # ============================================================================
 
    path('agregar_propietario/', views.agregar_propietario, name='agregar_propietario'),
    path('agregar_taxi/', views.agregar_taxi, name='agregar_taxi'),
    path('agregar_conductor/', views.agregar_conductor, name='agregar_conductor'),
    path('agregar_entrega/', views.agregar_entregada, name='agregar_entrega'),
    path('agregar_gasto_taxi/', views.agregar_gasto_taxi, name='agregar_gasto_taxi'),
    path('api/listar_entregas/', views.listar_entregas_ajax, name='listar_entregas_ajax'),
    path('api/obtener_entrega/<int:entrega_id>/', views.obtener_entrega_ajax, name='obtener_entrega_ajax'),
    path('api/editar_entrega/', views.editar_entrega_ajax, name='editar_entrega_ajax'),
    path('api/listar_propietarios/', views.listar_propietarios_ajax, name='listar_propietarios_ajax'),
    path('api/obtener_propietario/<int:propietario_id>/', views.obtener_propietario_ajax, name='obtener_propietario_ajax'),
    path('api/editar_propietario/', views.editar_propietario_ajax, name='editar_propietario_ajax'),
    path('api/listar_taxis/', views.listar_taxis_ajax, name='listar_taxis_ajax'),
    path('api/obtener_taxi/<int:taxi_id>/', views.obtener_taxi_ajax, name='obtener_taxi_ajax'),
    path('api/editar_taxi/', views.editar_taxi_ajax, name='editar_taxi_ajax'),
    path('api/listar_conductores/', views.listar_conductores_ajax, name='listar_conductores_ajax'),
    path('api/obtener_conductor/<int:conductor_id>/', views.obtener_conductor_ajax, name='obtener_conductor_ajax'),
    path('api/editar_conductor/', views.editar_conductor_ajax, name='editar_conductor_ajax'),
    path('api/listar_gastos_taxi/', views.listar_gastos_taxi_ajax, name='listar_gastos_taxi_ajax'),
    path('api/obtener_gasto_taxi/<int:gasto_id>/', views.obtener_gasto_taxi_ajax, name='obtener_gasto_taxi_ajax'),
    path('api/editar_gasto_taxi/', views.editar_gasto_taxi_ajax, name='editar_gasto_taxi_ajax'),


]