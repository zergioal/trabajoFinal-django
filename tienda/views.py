from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Avg, Count, Sum
from django.db import transaction

from .models import Categoria, Producto, Orden, OrdenProducto, Resena
from .serializers import (
    CategoriaSerializer, ProductoSerializer, OrdenSerializer,
    ResenaSerializer, CrearOrdenSerializer,
)


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

    @action(detail=True, methods=["get"])
    def productos(self, request, pk=None):
        categoria = self.get_object()
        productos = Producto.objects.filter(categoria=categoria, disponible=True)
        serializer = ProductoSerializer(productos, many=True)
        return Response(serializer.data)


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related("categoria").filter(disponible=True)
    serializer_class = ProductoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        tipo = self.request.query_params.get("tipo")
        categoria = self.request.query_params.get("categoria")
        precio_max = self.request.query_params.get("precio_max")

        if tipo:
            queryset = queryset.filter(tipo=tipo)
        if categoria:
            queryset = queryset.filter(categoria__id=categoria)
        if precio_max:
            queryset = queryset.filter(precio__lte=precio_max)
        return queryset

    @action(detail=True, methods=["get"])
    def resenas(self, request, pk=None):
        producto = self.get_object()
        resenas = Resena.objects.filter(producto=producto, aprobada=True)
        serializer = ResenaSerializer(resenas, many=True)
        return Response(serializer.data)


class OrdenViewSet(viewsets.ModelViewSet):
    queryset = Orden.objects.all()
    serializer_class = OrdenSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        email = self.request.query_params.get("email")
        estado = self.request.query_params.get("estado")
        if email:
            queryset = queryset.filter(email_comprador=email)
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset


class ResenaListCreateView(generics.ListCreateAPIView):
    serializer_class = ResenaSerializer

    def get_queryset(self):
        return Resena.objects.filter(aprobada=True)


# Custom API: Crear Orden con logica de negocio
class CrearOrdenAPIView(APIView):
    def post(self, request):
        serializer = CrearOrdenSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        productos = Producto.objects.filter(id__in=data["productos_ids"], disponible=True)
        total = sum(p.precio for p in productos)

        with transaction.atomic():
            orden = Orden.objects.create(
                email_comprador=data["email_comprador"],
                nombre_comprador=data["nombre_comprador"],
                total=total,
                estado="completada",
                codigo_transaccion=data.get("codigo_transaccion") or None,
            )
            for producto in productos:
                OrdenProducto.objects.create(
                    orden=orden,
                    producto=producto,
                    precio_al_comprar=producto.precio,
                )
                producto.ventas_totales += 1
                producto.save(update_fields=["ventas_totales"])

        return Response(
            {"mensaje": "Orden creada exitosamente.", "orden_id": orden.id, "total": str(total)},
            status=status.HTTP_201_CREATED,
        )


# Custom API: Estadisticas de la tienda
class EstadisticasAPIView(APIView):
    def get(self, request):
        total_productos = Producto.objects.filter(disponible=True).count()
        total_ordenes = Orden.objects.filter(estado="completada").count()
        ingresos = Orden.objects.filter(estado="completada").aggregate(total=Sum("total"))["total"] or 0
        producto_mas_vendido = (
            Producto.objects.filter(disponible=True)
            .order_by("-ventas_totales")
            .values("id", "nombre", "ventas_totales")
            .first()
        )
        top_categorias = (
            Categoria.objects.annotate(num_productos=Count("productos"))
            .order_by("-num_productos")
            .values("id", "nombre", "num_productos")[:5]
        )

        return Response({
            "total_productos_disponibles": total_productos,
            "total_ordenes_completadas": total_ordenes,
            "ingresos_totales": str(ingresos),
            "producto_mas_vendido": producto_mas_vendido,
            "top_categorias": list(top_categorias),
        })
