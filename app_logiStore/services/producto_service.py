"""
Servicios para gestión de productos e inventario
"""

from django.core.exceptions import ValidationError
from ..models import Categoria, UnidadMedida, Inventario
import logging

logger = logging.getLogger('app_logiStore')

class ProductoService:
    """Servicio para operaciones de productos"""
    
    @staticmethod
    def validar_codigo_unico(codigo, producto_id=None):
        """
        Validar que el código del producto sea único
        EXACTAMENTE la misma lógica que tenías
        """
        codigo = codigo.strip().upper()
        filtro = Inventario.objects.filter(codigo=codigo)
        
        if producto_id:
            filtro = filtro.exclude(id=producto_id)
            
        if filtro.exists():
            producto_existente = filtro.first()
            raise ValidationError(f'Ya existe un producto con el código "{codigo}": {producto_existente.nombre_producto}')
        
        return True
    
    @staticmethod
    def preparar_datos_producto(datos_form):
        """
        Preparar y limpiar datos del formulario
        EXACTAMENTE la misma lógica que tenías
        """
        return {
            'codigo': datos_form.get('codigo', '').strip().upper(),
            'nombre': datos_form.get('nombre', '').strip(),
            'descripcion': datos_form.get('descripcion', '').strip(),
            'categoria_id': datos_form.get('categoria_id'),
            'precio_compra': float(datos_form.get('precio_compra') or 0),
            'precio_venta': float(datos_form.get('precio_venta') or 0),
            'stock_inicial': int(datos_form.get('stock_inicial') or 0),
            'stock_minimo': int(datos_form.get('stock_minimo') or 0),
            'unidad_medida': datos_form.get('unidad_medida'),
            'proveedor': datos_form.get('proveedor', '').strip(),
        }
    
    @staticmethod
    def obtener_datos_formulario():
        """
        Obtener datos necesarios para los formularios
        EXACTAMENTE la misma lógica que tenías
        """
        return {
            'categorias': Categoria.objects.filter(estado_categoria=True).order_by('nombre'),
            'unidades_medida': UnidadMedida.objects.filter(estado_unidad=True).order_by('nombre')
        }
    
    @staticmethod
    def crear_producto(datos_producto, usuario_creador):
        """
        Crear nuevo producto
        EXACTAMENTE la misma lógica que tenías
        """
        # Validar código único
        ProductoService.validar_codigo_unico(datos_producto['codigo'])
        
        logger.info(f'ProductoService CREACION - Usuario {usuario_creador.username} creando producto código: {datos_producto["codigo"]}, nombre: {datos_producto["nombre"]}')
        
        # Obtener relaciones
        categoria = Categoria.objects.get(id=datos_producto['categoria_id'])
        unidad_medida_seleccionada = UnidadMedida.objects.get(id=datos_producto['unidad_medida'])

        # Crear producto - MISMA lógica
        producto = Inventario.objects.create(
            codigo=datos_producto['codigo'],
            nombre_producto=datos_producto['nombre'],
            descripcion=datos_producto['descripcion'],
            categoria=categoria,
            precio_compra=datos_producto['precio_compra'],
            precio_venta=datos_producto['precio_venta'],
            stock_inicial=datos_producto['stock_inicial'],
            stock_minimo=datos_producto['stock_minimo'],
            unidad_medida=unidad_medida_seleccionada,
            proveedor=datos_producto['proveedor'],
            usuario_creacion=usuario_creador,
            usuario_modificacion=usuario_creador
        )

        logger.info(f'ProductoService EXITO - Usuario {usuario_creador.username} agregó producto código: {datos_producto["codigo"]}, nombre: {datos_producto["nombre"]}')
        
        return producto
    
    @staticmethod
    def buscar_producto_por_codigo(codigo):
        """
        Buscar producto por código
        EXACTAMENTE la misma lógica que tenías
        """
        codigo_buscar = codigo.strip().upper()
        
        logger.info(f'ProductoService BÚSQUEDA - Buscando producto código: {codigo_buscar}')
        
        try:
            producto = Inventario.objects.get(codigo=codigo_buscar)
            logger.info(f'ProductoService ENCONTRADO - Producto {codigo_buscar} encontrado: {producto.nombre_producto}')
            return producto
        except Inventario.DoesNotExist:
            logger.warning(f'ProductoService NO ENCONTRADO - Producto con código {codigo_buscar} no encontrado')
            return None
    
    @staticmethod
    def actualizar_producto(producto, datos_producto, usuario_modificador):
        """
        Actualizar producto existente
        EXACTAMENTE la misma lógica que tenías
        """
        # Validar código único (excepto el producto actual)
        ProductoService.validar_codigo_unico(datos_producto['codigo'], producto.id)
        
        # Log estado ANTES - MISMA lógica
        logger.info(f'ProductoService ANTES - Producto ID:{producto.id}, Código:{producto.codigo}, '
                   f'nombre:{producto.nombre_producto}, descripción:{producto.descripcion}, '
                   f'categoría:{producto.categoria.nombre if producto.categoria else None}, Precio_Compra:{producto.precio_compra}, '
                   f'Precio_Venta:{producto.precio_venta}, Stock:{producto.stock_inicial}, '
                   f'stock_minimo:{producto.stock_minimo}, unidad_medida:{producto.unidad_medida}, '
                   f'proveedor:{producto.proveedor}')
        
        # Obtener relaciones para actualizar
        categorias = Categoria.objects.filter(estado_categoria=True)
        unidades_medida = UnidadMedida.objects.filter(estado_unidad=True)
        
        # Actualizar campos - MISMA lógica
        producto.codigo = datos_producto['codigo']
        producto.nombre_producto = datos_producto['nombre']
        producto.descripcion = datos_producto['descripcion']
        producto.categoria = categorias.get(id=datos_producto['categoria_id'])
        producto.precio_compra = datos_producto['precio_compra']
        producto.precio_venta = datos_producto['precio_venta']
        producto.stock_inicial = datos_producto['stock_inicial']
        producto.stock_minimo = datos_producto['stock_minimo']
        producto.unidad_medida = unidades_medida.get(id=datos_producto['unidad_medida'])
        producto.proveedor = datos_producto['proveedor']
        producto.usuario_modificacion = usuario_modificador

        # Se ejecuta la validación personalizada del modelo
        producto.save()

        # Log estado DESPUÉS - MISMA lógica
        logger.info(f'ProductoService DESPUÉS - Producto ID:{producto.id}, Código:{producto.codigo}, '
                   f'nombre:{producto.nombre_producto}, descripción:{producto.descripcion}, '
                   f'categoría:{producto.categoria.nombre if producto.categoria else None}, Precio_Compra:{producto.precio_compra}, '
                   f'Precio_Venta:{producto.precio_venta}, Stock:{producto.stock_inicial}, '
                   f'stock_minimo:{producto.stock_minimo}, unidad_medida:{producto.unidad_medida}, '
                   f'proveedor:{producto.proveedor}')

        logger.info(f'ProductoService MODIFICACIÓN_EXITOSA - Usuario {usuario_modificador.username} '
                   f'modificó producto {producto.codigo} exitosamente')
        
        return producto