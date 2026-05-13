from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group, Permission
from .models import UnidadMedida, Usuarios, Grupo

class UsuariosAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'mostrar_grupos')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'tipo_documento')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'documento')
    
    # Agregar campos personalizados a los fieldsets
    fieldsets = UserAdmin.fieldsets + (
        ('Información Personal Adicional', {
            'fields': ('telefono', 'documento', 'tipo_documento', 'fecha_nacimiento')
        }),
    )
    
    # Campos para el formulario de creación
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información Personal Adicional', {
            'fields': ('telefono', 'documento', 'tipo_documento', 'fecha_nacimiento')
        }),
    )
    
    def mostrar_grupos(self, obj):
        """Muestra los grupos del usuario en la lista"""
        grupos = obj.groups.all()
        if grupos:
            return ", ".join([grupo.name for grupo in grupos])
        return "Sin grupo"
    mostrar_grupos.short_description = 'Grupos'

# Personalizar el admin de grupos para mostrar mejor información
class GrupoAdmin(admin.ModelAdmin):
    list_display = ('name', 'contar_usuarios', 'mostrar_permisos')
    search_fields = ('name',)
    filter_horizontal = ('permissions',)  # Interfaz más amigable para seleccionar permisos
    
    def contar_usuarios(self, obj):
        return obj.user_set.count()
    contar_usuarios.short_description = 'Usuarios'
    
    def mostrar_permisos(self, obj):
        permisos = obj.permissions.all()[:3]  # Mostrar solo los primeros 3
        if permisos:
            nombres = [p.name for p in permisos]
            resultado = ", ".join(nombres)
            if obj.permissions.count() > 3:
                resultado += f" (+{obj.permissions.count() - 3} más)"
            return resultado
        return "Sin permisos"
    mostrar_permisos.short_description = 'Permisos'

class UnidadMedidaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'abreviatura', 'fecha_creacion', 'fecha_modificacion')
    search_fields = ('nombre', 'abreviatura')
    list_filter = ('fecha_creacion', 'fecha_modificacion')

# Registrar los modelos usuario con admin personalizado
admin.site.register(Usuarios, UsuariosAdmin)

# grupo con admin personalizado (Aparecerá en APP_LOGISTORE)
admin.site.register(Grupo, GrupoAdmin)
admin.site.register(UnidadMedida, UnidadMedidaAdmin)

admin.site.unregister(Group) # Desregistrar el Group original para evitar duplicados

# Configuración del sitio admin
admin.site.site_header = "LogiStore - Administración"
admin.site.site_title = "LogiStore Admin"
admin.site.index_title = "Panel de Control LogiStore"



