from django.db import models
from django.core.exceptions import ValidationError

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de la Categoría")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_categoria = models.BooleanField(default=True, verbose_name="Estado de la Categoría")

    def clean(self):
        # Asegurar que el nombre de la categoría esté en mayúsculas
        self.nombre = self.nombre.upper()
        if not self.nombre:
            raise ValidationError('El nombre de la categoría no puede estar vacío.')
    
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "inv_categoria"
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre

class UnidadMedida(models.Model):
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre de la Unidad de Medida")
    abreviatura = models.CharField(max_length=10, unique=True, verbose_name="Abreviatura")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_unidad = models.BooleanField(default=True, verbose_name="Estado de la Unidad de Medida")

    class Meta:
        db_table = "inv_unidad_medida"
        verbose_name = "Unidad de Medida"
        verbose_name_plural = "Unidades de Medida"

    def __str__(self):
        return self.nombre

class Inventario(models.Model):
    # Importar Usuarios desde el módulo usuario
    from .usuario import Usuarios
    
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código del Producto")
    nombre_producto = models.CharField(max_length=100, verbose_name="Nombre del Producto")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Categoría")
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio de Compra")
    precio_venta = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio de Venta")
    stock_inicial = models.PositiveIntegerField(default=0, verbose_name="Stock Inicial")
    stock_minimo = models.PositiveIntegerField(default=0, verbose_name="Stock Mínimo")
    unidad_medida = models.ForeignKey(UnidadMedida, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Unidad de Medida")
    proveedor = models.CharField(max_length=100, blank=True, null=True, verbose_name="Proveedor")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_producto = models.BooleanField(default=True, verbose_name="Estado del Producto")
    usuario_creacion = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Usuario Creador")
    usuario_modificacion = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, related_name='productos_modificados', verbose_name="Usuario Modificador")

    def clean(self):
        """Validación personalizada para el modelo Inventario"""
        if not all([self.codigo, self.nombre_producto, self.categoria_id]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        if self.precio_venta <= self.precio_compra:
            raise ValidationError("El precio de venta debe ser mayor que el precio de compra.")
        if self.stock_inicial <= 0 or self.stock_minimo <= 0:
            raise ValidationError("Los valores de stock no pueden ser negativos o cero.")

    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "inv_inventario"
        verbose_name = "Inventario"
        verbose_name_plural = "Inventarios"

    def __str__(self):
        return self.nombre_producto