# Tienda de Productos Digitales

API REST desarrollada con Django y Django Rest Framework para la gestión de una tienda de productos digitales (eBooks, software, música, cursos y plantillas).

## Tecnologías

- Python 3.13
- Django 4.2
- Django Rest Framework 3.14
- SQLite

## Instalación

```bash
# Crear entorno virtual
py -3.13 -m venv .venv

# Activar entorno virtual
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/Mac

# Instalar dependencias
pip install -r requirements.txt

# Crear tablas en la base de datos
python manage.py makemigrations tienda
python manage.py migrate

# Crear usuario administrador
python manage.py createsuperuser

# Iniciar el servidor
python manage.py runserver
```

## Modelos

| Modelo | Descripción |
|---|---|
| `Categoria` | Categorías de productos (ej: eBook, Curso) |
| `Producto` | Producto digital con precio, tipo y URL de descarga |
| `Orden` | Orden de compra asociada a uno o más productos |
| `OrdenProducto` | Tabla intermedia que guarda el precio al momento de compra |
| `Resena` | Reseña de un producto hecha por un comprador |

## Validaciones personalizadas

- **`validar_precio`**: el precio no puede ser negativo.
- **`validar_calificacion`**: la calificación de una reseña debe estar entre 1 y 5.

## Endpoints de la API

### Recursos principales

| Método | URL | Descripción |
|---|---|---|
| GET / POST | `/api/categorias/` | Listar y crear categorías |
| GET / PUT / DELETE | `/api/categorias/{id}/` | Detalle, editar y eliminar categoría |
| GET | `/api/categorias/{id}/productos/` | Productos de una categoría |
| GET / POST | `/api/productos/` | Listar y crear productos |
| GET / PUT / DELETE | `/api/productos/{id}/` | Detalle, editar y eliminar producto |
| GET | `/api/productos/{id}/resenas/` | Reseñas aprobadas de un producto |
| GET / POST | `/api/ordenes/` | Listar y crear órdenes |
| GET / PUT / DELETE | `/api/ordenes/{id}/` | Detalle, editar y eliminar orden |
| GET / POST | `/api/resenas/` | Listar y crear reseñas |

### Filtros disponibles

```
GET /api/productos/?tipo=ebook
GET /api/productos/?categoria=1
GET /api/productos/?precio_max=50
GET /api/ordenes/?email=usuario@email.com
GET /api/ordenes/?estado=completada
```

### APIs personalizadas

#### POST `/api/crear-orden/`
Crea una orden de compra con lógica de negocio: valida disponibilidad de productos, calcula el total automáticamente y actualiza el contador de ventas.

**Body:**
```json
{
  "email_comprador": "cliente@email.com",
  "nombre_comprador": "Juan Pérez",
  "productos_ids": [1, 2, 3],
  "codigo_transaccion": "TXN-001"
}
```

**Respuesta:**
```json
{
  "mensaje": "Orden creada exitosamente.",
  "orden_id": 1,
  "total": "49.97"
}
```

#### GET `/api/estadisticas/`
Retorna métricas generales de la tienda.

**Respuesta:**
```json
{
  "total_productos_disponibles": 10,
  "total_ordenes_completadas": 5,
  "ingresos_totales": "249.95",
  "producto_mas_vendido": {
    "id": 1,
    "nombre": "Curso de Django",
    "ventas_totales": 12
  },
  "top_categorias": [...]
}
```

## Panel de administración

Acceder en `http://127.0.0.1:8000/admin/` con el superusuario creado.

Modelos registrados:
- **Categoria**: con filtros por estado activo
- **Producto**: con filtros por tipo, categoría y disponibilidad
- **Orden**: con inline de productos comprados y filtros por estado
- **Resena**: con acción para aprobar reseñas en lote
