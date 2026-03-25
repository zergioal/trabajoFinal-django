from django.db import models
from django.core.exceptions import ValidationError


def validar_precio(value):
    if value < 0:
        raise ValidationError("El precio no puede ser negativo.")


def validar_calificacion(value):
    if value < 1 or value > 5:
        raise ValidationError("La calificacion debe estar entre 1 y 5.")


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    TIPO_CHOICES = [
        ("ebook", "eBook"),
        ("software", "Software"),
        ("musica", "Musica"),
        ("curso", "Curso"),
        ("plantilla", "Plantilla"),
    ]

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[validar_precio])
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, related_name="productos")
    archivo_url = models.URLField(help_text="URL de descarga del producto digital")
    imagen_url = models.URLField(blank=True, help_text="URL de la imagen de portada")
    disponible = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    ventas_totales = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"{self.nombre} (${self.precio})"


class Orden(models.Model):
    ESTADO_CHOICES = [
        ("pendiente", "Pendiente"),
        ("completada", "Completada"),
        ("cancelada", "Cancelada"),
        ("reembolsada", "Reembolsada"),
    ]

    email_comprador = models.EmailField()
    nombre_comprador = models.CharField(max_length=200)
    productos = models.ManyToManyField(Producto, through="OrdenProducto")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default="pendiente")
    total = models.DecimalField(max_digits=10, decimal_places=2, validators=[validar_precio])
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    codigo_transaccion = models.CharField(max_length=100, blank=True, unique=True, null=True)

    class Meta:
        verbose_name = "Orden"
        verbose_name_plural = "Ordenes"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Orden #{self.id} - {self.email_comprador} ({self.estado})"


class OrdenProducto(models.Model):
    orden = models.ForeignKey(Orden, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    precio_al_comprar = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("orden", "producto")

    def __str__(self):
        return f"{self.orden} - {self.producto.nombre}"


class Resena(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="resenas")
    email_autor = models.EmailField()
    nombre_autor = models.CharField(max_length=100)
    calificacion = models.PositiveSmallIntegerField(validators=[validar_calificacion])
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    aprobada = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Resena"
        verbose_name_plural = "Resenas"
        ordering = ["-fecha_creacion"]
        unique_together = ("producto", "email_autor")

    def __str__(self):
        return f"Resena de {self.nombre_autor} para {self.producto.nombre} ({self.calificacion}/5)"
