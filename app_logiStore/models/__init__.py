"""
Importar todos los modelos para mantener compatibilidad total.
Esto permite que los imports existentes sigan funcionando:
- from .models import Usuarios
- from .models import Inventario
- etc.
"""

# Modelos de usuario
from .usuario import Usuarios, Grupo

# Modelos de inventario
from .inventario import Categoria, UnidadMedida, Inventario

# Modelos de caja
from .caja import baseCaja

# Modelos de cliente
from .cliente import clientes

# Modelos de taxi
from .taxi import Propietario, Taxi, Conductor, Entrega, GastosTaxi


# Mantener compatibilidad con imports existentes
__all__ = [
    'Usuarios',
    'Grupo', 
    'Categoria',
    'UnidadMedida',
    'Inventario',
    'baseCaja',
    'clientes',
    'Propietario',
    'Taxi',
    'Conductor',
    'Entrega',
    'GastosTaxi',
]