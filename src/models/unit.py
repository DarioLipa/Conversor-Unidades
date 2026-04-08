"""Domain models for unit categories and conversion metadata."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ConversionKind(str, Enum):
    """Supported conversion algorithms by category."""

    FACTOR = "factor"
    TEMPERATURE = "temperature"
    CURRENCY = "currency"


@dataclass(frozen=True)
class UnitCategory:
    """Represents a conversion category and its available units."""

    key: str
    name: str
    icon: str
    units: tuple[str, ...]
    kind: ConversionKind
    factors: dict[str, float] | None = None


CATEGORIES: dict[str, UnitCategory] = {
    "length": UnitCategory(
        key="length",
        name="Longitud",
        icon="L",
        units=("km", "m", "cm", "mm", "milla", "pie", "pulgada", "yarda"),
        kind=ConversionKind.FACTOR,
        factors={
            "km": 1000.0,
            "m": 1.0,
            "cm": 0.01,
            "mm": 0.001,
            "milla": 1609.344,
            "pie": 0.3048,
            "pulgada": 0.0254,
            "yarda": 0.9144,
        },
    ),
    "mass": UnitCategory(
        key="mass",
        name="Peso/Masa",
        icon="M",
        units=("kg", "g", "mg", "lb", "oz", "tonelada"),
        kind=ConversionKind.FACTOR,
        factors={
            "kg": 1.0,
            "g": 0.001,
            "mg": 0.000001,
            "lb": 0.45359237,
            "oz": 0.028349523125,
            "tonelada": 1000.0,
        },
    ),
    "temperature": UnitCategory(
        key="temperature",
        name="Temperatura",
        icon="T",
        units=("Celsius", "Fahrenheit", "Kelvin"),
        kind=ConversionKind.TEMPERATURE,
    ),
    "currency": UnitCategory(
        key="currency",
        name="Monedas",
        icon="$",
        units=("USD", "PEN", "EUR", "GBP", "JPY", "BRL", "CLP", "BOB"),
        kind=ConversionKind.CURRENCY,
    ),
    "speed": UnitCategory(
        key="speed",
        name="Velocidad",
        icon="V",
        units=("km/h", "m/s", "mph", "nudos"),
        kind=ConversionKind.FACTOR,
        factors={
            "km/h": 1.0,
            "m/s": 3.6,
            "mph": 1.609344,
            "nudos": 1.852,
        },
    ),
    "area": UnitCategory(
        key="area",
        name="Área",
        icon="A",
        units=("m²", "km²", "hectárea", "pie²", "acre"),
        kind=ConversionKind.FACTOR,
        factors={
            "m²": 1.0,
            "km²": 1_000_000.0,
            "hectárea": 10_000.0,
            "pie²": 0.09290304,
            "acre": 4046.8564224,
        },
    ),
    "volume": UnitCategory(
        key="volume",
        name="Volumen",
        icon="Vol",
        units=("litro", "ml", "m³", "galón", "onza líquida"),
        kind=ConversionKind.FACTOR,
        factors={
            "litro": 1.0,
            "ml": 0.001,
            "m³": 1000.0,
            "galón": 3.785411784,
            "onza líquida": 0.0295735295625,
        },
    ),
}
