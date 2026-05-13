from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings

class Propietario(models.Model):

    documento = models.PositiveBigIntegerField(unique=True, verbose_name="Documento del Propietario")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Propietario")
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name="Teléfono del Propietario")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_propietario = models.BooleanField(default=True, verbose_name="Estado del Propietario")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='propietarios_creados',
        verbose_name="Usuario Creador"
    )
    usuario_modificacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='propietarios_modificados',
        verbose_name="Usuario Modificador"
    )

    def clean(self):
        """Validación personalizada para el modelo propietario"""
        if not all([self.documento, self.nombre]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        elif self.documento <= 0:
            raise ValidationError("El número de documento no puede ser cero o negativo.")
    
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "taxi_propietario"
        verbose_name = "Propietario de Taxi"
        verbose_name_plural = "Propietarios de Taxi"
    

    def __str__(self):
        return self.nombre
    
class Taxi(models.Model):

    placa = models.CharField(max_length=20, unique=True, verbose_name="Placa del Taxi")
    marca = models.CharField(max_length=50, verbose_name="Marca del Taxi")
    modelo = models.CharField(max_length=50, verbose_name="Modelo del Taxi")
    año = models.PositiveIntegerField(verbose_name="Año del Taxi")
    propietario = models.ForeignKey(Propietario, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Propietario del Taxi")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_taxi = models.BooleanField(default=True, verbose_name="Estado del Taxi")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='taxis_creados',
        verbose_name="Usuario Creador"
    )
    usuario_modificacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='taxis_modificados',
        verbose_name="Usuario Modificador"
    )

    def clean(self):
        """Validación personalizada para el modelo taxi"""
        if not all([self.placa, self.marca, self.modelo, self.año]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        

    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "taxi_datos"
        verbose_name = "Taxi"
        verbose_name_plural = "Taxis"

    def __str__(self):
        return f"{self.marca} {self.modelo} ({self.placa})"
    
class Conductor(models.Model):

    documento = models.PositiveBigIntegerField(unique=True, verbose_name="Documento del Conductor")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Conductor")
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name="Teléfono del Conductor")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_conductor = models.BooleanField(default=True, verbose_name="Estado del Conductor")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='conductores_creados',
        verbose_name="Usuario Creador"
    )
    usuario_modificacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='conductores_modificados',
        verbose_name="Usuario Modificador"
    )

    def clean(self):
        """Validación personalizada para el modelo conductor"""
        if not all([self.documento, self.nombre]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        elif self.documento <= 0:
            raise ValidationError("El número de documento no puede ser cero o negativo.")
        
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "taxi_conductor"
        verbose_name = "Conductor de Taxi"
        verbose_name_plural = "Conductores de Taxi"
    
    def __str__(self):
        return self.nombre
    
class Entrega(models.Model):

    id_entrega = models.BigAutoField(primary_key=True, verbose_name="ID de la Entrega")
    taxi = models.ForeignKey(Taxi, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Taxi")
    conductor = models.ForeignKey(Conductor, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Conductor que Entrega")
    valor_entrega = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor de la Entrega")
    fecha_entrega = models.DateTimeField(verbose_name="Fecha de Entrega")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_entrega = models.BooleanField(default=True, verbose_name="Estado de la Entrega")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='entregas_creadas',
        verbose_name="Usuario Creador"
    )
    usuario_modificacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='entregas_modificadas',
        verbose_name="Usuario Modificador"
    )

    def clean(self):
        """Validación personalizada para el modelo entrega"""
        if not all([self.taxi, self.conductor, self.valor_entrega]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        elif self.valor_entrega <= 0:
            raise ValidationError("El valor de la entrega no puede ser cero o negativo.")
        
        
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "taxi_entrega"
        verbose_name = "Entrega de Taxi"
        verbose_name_plural = "Entregas de Taxi"

    def __str__(self):
        return str(self.id_entrega)
    
class GastosTaxi(models.Model):

    CATEGORIAS_GASTO = [
        ('DIARIOS', 'Diarios'),
        ('MANTENIMIENTO', 'Mantenimiento'),
        ('COMBUSTIBLE', 'Combustible'),
        ('OTROS', 'Otros'),
    ]

    id_gasto = models.BigAutoField(primary_key=True, verbose_name="ID del Gasto")
    taxi = models.ForeignKey(Taxi, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Taxi")
    categoria_gasto = models.CharField(
        max_length=50,
        choices=CATEGORIAS_GASTO,
        verbose_name="Categoría del Gasto"
    )
    descripcion_gasto = models.CharField(max_length=255, verbose_name="Descripción del Gasto")
    valor_gasto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor del Gasto")
    fecha_gasto = models.DateTimeField(verbose_name="Fecha del Gasto")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_gasto = models.BooleanField(default=True, verbose_name="Estado del Gasto")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='gastos_creados',
        verbose_name="Usuario Creador"
    )
    usuario_modificacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='gastos_modificados',
        verbose_name="Usuario Modificador"
    )

    def clean(self):
        """Validación personalizada para el modelo GastosTaxi"""
        if not all([self.taxi, self.categoria_gasto, self.descripcion_gasto, self.valor_gasto]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        elif self.valor_gasto <= 0:
            raise ValidationError("El valor del gasto no puede ser cero o negativo.")
        
        
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "taxi_gastos"
        verbose_name = "Gasto de Taxi"
        verbose_name_plural = "Gastos de Taxi"

    def __str__(self):
        return str(self.id_gasto)