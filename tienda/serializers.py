from rest_framework import serializers
from .models import Categoria, Producto, Orden, OrdenProducto, Resena
from django.db.models import Avg


class CategoriaSerializer(serializers.ModelSerializer):
    total_productos = serializers.SerializerMethodField()

    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion", "activa", "fecha_creacion", "total_productos"]
        read_only_fields = ["fecha_creacion"]

    def get_total_productos(self, obj):
        return obj.productos.filter(disponible=True).count()


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    calificacion_promedio = serializers.SerializerMethodField()
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)

    class Meta:
        model = Producto
        fields = [
            "id", "nombre", "descripcion", "precio", "tipo", "tipo_display",
            "categoria", "categoria_nombre", "archivo_url", "imagen_url",
            "disponible", "fecha_creacion", "fecha_actualizacion",
            "ventas_totales", "calificacion_promedio",
        ]
        read_only_fields = ["fecha_creacion", "fecha_actualizacion", "ventas_totales"]

    def get_calificacion_promedio(self, obj):
        promedio = obj.resenas.filter(aprobada=True).aggregate(Avg("calificacion"))["calificacion__avg"]
        return round(promedio, 2) if promedio else None


class ResenaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resena
        fields = ["id", "producto", "email_autor", "nombre_autor", "calificacion", "comentario", "fecha_creacion", "aprobada"]
        read_only_fields = ["fecha_creacion", "aprobada"]


class OrdenProductoSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source="producto.nombre", read_only=True)

    class Meta:
        model = OrdenProducto
        fields = ["producto", "producto_nombre", "precio_al_comprar"]


class OrdenSerializer(serializers.ModelSerializer):
    items = OrdenProductoSerializer(source="ordenproducto_set", many=True, read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Orden
        fields = [
            "id", "email_comprador", "nombre_comprador", "estado", "estado_display",
            "total", "fecha_creacion", "fecha_actualizacion", "codigo_transaccion", "items",
        ]
        read_only_fields = ["fecha_creacion", "fecha_actualizacion"]


class CrearOrdenSerializer(serializers.Serializer):
    email_comprador = serializers.EmailField()
    nombre_comprador = serializers.CharField(max_length=200)
    productos_ids = serializers.ListField(
        child=serializers.IntegerField(), min_length=1,
        help_text="Lista de IDs de productos a comprar"
    )
    codigo_transaccion = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_productos_ids(self, ids):
        productos = Producto.objects.filter(id__in=ids, disponible=True)
        if productos.count() != len(set(ids)):
            raise serializers.ValidationError("Uno o mas productos no existen o no estan disponibles.")
        return ids
