from django.db import models
from django.core.exceptions import ValidationError

class baseCaja(models.Model):
    # Importar Usuarios desde el módulo usuario
    from .usuario import Usuarios
    
    monto_inicial = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Monto Inicial")
    fecha_apertura = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Apertura")
    fecha_cierre = models.DateTimeField(blank=True, null=True, verbose_name="Fecha de Cierre")
    usuario_apertura = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, related_name='cajas_abiertas', verbose_name="Usuario Apertura")
    usuario_cierre = models.ForeignKey(Usuarios, on_delete=models.SET_NULL, blank=True, null=True, related_name='cajas_cerradas', verbose_name="Usuario Cierre")
    estado_caja = models.BooleanField(default=True, verbose_name="Estado de la Caja")

    def clean(self):
        """Validación personalizada para el modelo baseCaja"""
        if self.monto_inicial < 0:
            raise ValidationError("El monto inicial no puede ser negativo.")
        
    def save(self, *args, **kwargs):
        self.clean()  # Llama a la validación antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "inv_caja_base"
        verbose_name = "Base de Caja"
        verbose_name_plural = "Bases de Caja"

    def __str__(self):
        return f"Caja abierta el {self.fecha_apertura} con monto inicial {self.monto_inicial}"