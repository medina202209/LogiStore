from django.db import models
from django.core.exceptions import ValidationError

class clientes(models.Model):
    # Importar Usuarios desde el módulo usuario
    from .usuario import Usuarios
    
    tipo_documento = models.CharField(max_length=2, verbose_name="Tipo de Documento")
    documento = models.IntegerField(unique=True, verbose_name="Documento del Cliente")
    nombre_completo = models.CharField(max_length=100, verbose_name="Nombre Completo del Cliente")
    email = models.EmailField(blank=True, null=True, verbose_name="email")
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name="Teléfono")
    direccion = models.CharField(max_length=255, blank=True, null=True, verbose_name="Dirección")
    usuario_creacion = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Usuario Creador")
    usuario_modificacion = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, related_name='clientes_modificados', verbose_name="Usuario Modificador")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_modificacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Modificación")
    estado_cliente = models.BooleanField(default=True, verbose_name="Estado del Cliente")

    def clean(self):
        """Validación personalizada para el modelo agregar_cliente"""
        if not all([self.documento, self.nombre_completo]):
            raise ValidationError("Los campos obligatorios deben ser completados.")
        elif self.documento < 0:
            raise ValidationError("El número de documento no puede ser negativo.")
        
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "inv_clientes"
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nombre_completo