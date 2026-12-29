from pydantic import BaseModel, Field, field_validator
from typing import Literal 
from datetime import date

# Esquema Placas
class PlacaCreate(BaseModel):
    cantidad: int = Field(..., gt=0, description="Cantidad de placas producidas")
    ancho: float = Field(..., gt=0, description="Ancho de la placa en centímetros")
    Largo: float = Field(..., gt=0, description="Largo de la placa en centímetros")

# Esquema de la Ordenes de grabado
class OrdenCreate(BaseModel):
    cartonera: str
    nombre_diseno: str
    clave_diseno: str
    prioridad: Literal["Normal", "Urgente"] = "Normal"
    cyrel: Literal["250", "185", "155", "112", "Negativo"] = "250"
    dibujo: Literal["Hector", "Ricardo"]
    fecha_dibujo:date| None = None
    precio_unitario: float = 0.65
    placas: list[PlacaCreate] = Field(..., min_length=1, description="Lista de placas de la orden")

    @field_validator("precio_unitario")
    @classmethod
    def validar_precio_unitario(cls, valor: float) -> float:
        # Redondeamos a 2 decimales por seguridad en punto flotante
        valor_redondeado = round(valor, 2)
        if valor_redondeado not in (0.60, 0.65):
            raise ValueError("El precio unitario debe ser 0.60 o 0.65")
        return valor_redondeado

# Actualizaciones del proceso de grabado
class ProcesoUpdate(BaseModel):
    etapa: Literal["dibujo", "fotolito", "corte"]
    operador: Literal["Hector", "Ricardo"]
    fecha: date

# Facturacion de la orden
class FacturaUpdate(BaseModel):
    no_factura: str
    emisor: Literal["Emma", "Libra"]