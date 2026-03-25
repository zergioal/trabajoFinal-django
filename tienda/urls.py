from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoriaViewSet, ProductoViewSet, OrdenViewSet,
    ResenaListCreateView, CrearOrdenAPIView, EstadisticasAPIView,
)

router = DefaultRouter()
router.register(r"categorias", CategoriaViewSet, basename="categoria")
router.register(r"productos", ProductoViewSet, basename="producto")
router.register(r"ordenes", OrdenViewSet, basename="orden")

urlpatterns = [
    path("", include(router.urls)),
    path("resenas/", ResenaListCreateView.as_view(), name="resena-list-create"),
    path("crear-orden/", CrearOrdenAPIView.as_view(), name="crear-orden"),
    path("estadisticas/", EstadisticasAPIView.as_view(), name="estadisticas"),
]
