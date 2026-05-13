from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.core.exceptions import ValidationError

class Usuarios(AbstractUser):
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name="Teléfono")
    documento = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name="Documento")
    tipo_documento = models.CharField(max_length=10, choices=[
        ('CC', 'Cédula de Ciudadanía'),
        ('TI', 'Tarjeta de Identidad'),
        ('CE', 'Cédula de Extranjería'),
        ('NIT', 'NIT'),
        ('PAS', 'Pasaporte'),
        ('RC', 'Registro Civil'),
        ('NUIP', 'NUIP'),
    ], blank=True, null=True, verbose_name="tipo_documento")
    fecha_nacimiento = models.DateField(blank=True, null=True, verbose_name="fecha_nacimiento")

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        app_label = 'app_logiStore'
        permissions = [
            ("can_manage_users", "Puede gestionar usuarios"),
            ("can_manage_inventory", "Puede gestionar inventario"),
            ("can_agregar_productos", "Puede agregar productos"),
            ("can_modificar_productos", "Puede modificar productos"),
            ("can_eliminar_productos", "Puede eliminar productos"),
            ("can_gestionar_clientes", "Puede gestionar clientes"),
            ("can_agregar_clientes", "Puede agregar clientes"),
            ("can_modificar_clientes", "Puede modificar clientes"),
            ("can_eliminar_clientes", "Puede eliminar clientes"),
            ("can_manage_categories", "Puede gestionar categorías"),
            ("can_agregar_categorias", "Puede agregar categorías"),
            ("can_modificar_categorias", "Puede modificar categorías"),
            ("can_eliminar_categorias", "Puede eliminar categorías"),
            ("can_facturar", "Puede facturar"),
            ("can_gestionar_reportes", "Puede gestionar reportes"),
            ("can_gestionar_taxi", "Puede gestionar taxi"),
            ("can_abrir_caja", "Puede abrir caja"),
            ("can_cerrar_caja", "Puede cerrar caja"),
            ("can_gestionar_caja", "Puede gestionar caja")
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})"

class Grupo(Group):
    class Meta:
        proxy = True
        verbose_name = "Grupo de usuarios"
        verbose_name_plural = "Grupos de usuarios"
        app_label = 'app_logiStore'