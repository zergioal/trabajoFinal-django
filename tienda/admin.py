from django.contrib import admin
from django.db.models import Avg
from .models import Categoria, Producto, Orden, OrdenProducto, Resena


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "activa", "fecha_creacion")
    list_filter = ("activa",)
    search_fields = ("nombre",)


class OrdenProductoInline(admin.TabularInline):
    model = OrdenProducto
    extra = 0
    readonly_fields = ("precio_al_comprar",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "tipo", "categoria", "precio", "disponible", "ventas_totales", "fecha_creacion")
    list_filter = ("tipo", "categoria", "disponible")
    search_fields = ("nombre", "descripcion")
    readonly_fields = ("ventas_totales", "fecha_creacion", "fecha_actualizacion")


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre_comprador", "email_comprador", "total", "estado", "fecha_creacion")
    list_filter = ("estado",)
    search_fields = ("email_comprador", "nombre_comprador", "codigo_transaccion")
    readonly_fields = ("fecha_creacion", "fecha_actualizacion")
    inlines = [OrdenProductoInline]


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ("nombre_autor", "producto", "calificacion", "aprobada", "fecha_creacion")
    list_filter = ("aprobada", "calificacion")
    search_fields = ("nombre_autor", "email_autor", "comentario")
    actions = ["aprobar_resenas"]

    def aprobar_resenas(self, request, queryset):
        queryset.update(aprobada=True)
        self.message_user(request, f"{queryset.count()} resenas aprobadas.")
    aprobar_resenas.short_description = "Aprobar resenas seleccionadas"
