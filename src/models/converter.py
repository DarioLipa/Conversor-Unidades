"""Conversion engine for unit, temperature, and currency calculations."""

from __future__ import annotations

from math import isfinite

from src.models.unit import CATEGORIES, ConversionKind, UnitCategory


class ConversionError(ValueError):
    """Raised when a conversion cannot be completed safely."""


class UnitConverter:
    """Provides category-aware conversion operations independent of the GUI."""

    def __init__(self) -> None:
        """Initialize the converter with the static category catalog."""
        self.categories = CATEGORIES

    def get_category(self, category_key: str) -> UnitCategory:
        """Return the category metadata for a key."""
        try:
            return self.categories[category_key]
        except KeyError as exc:
            raise ConversionError(f"Categoría no soportada: {category_key}") from exc

    def convert(
        self,
        value: float,
        from_unit: str,
        to_unit: str,
        category_key: str,
        currency_rates: dict[str, float] | None = None,
    ) -> float:
        """Convert a value between two units in the selected category."""
        if not isfinite(value):
            raise ConversionError("El valor debe ser un número finito.")

        category = self.get_category(category_key)
        if from_unit == to_unit:
            return value

        if category.kind is ConversionKind.FACTOR:
            return self._convert_by_factor(value, from_unit, to_unit, category)
        if category.kind is ConversionKind.TEMPERATURE:
            return self._convert_temperature(value, from_unit, to_unit)
        if category.kind is ConversionKind.CURRENCY:
            return self._convert_currency(value, from_unit, to_unit, currency_rates or {})

        raise ConversionError("Tipo de conversión no soportado.")

    def _convert_by_factor(
        self,
        value: float,
        from_unit: str,
        to_unit: str,
        category: UnitCategory,
    ) -> float:
        """Convert using a base-unit factor table."""
        factors = category.factors or {}
        if from_unit not in factors or to_unit not in factors:
            raise ConversionError("Unidad no disponible para esta categoría.")
        base_value = value * factors[from_unit]
        result = base_value / factors[to_unit]
        self._ensure_finite(result)
        return result

    def _convert_temperature(self, value: float, from_unit: str, to_unit: str) -> float:
        """Convert temperatures by normalizing through Celsius."""
        if from_unit == "Celsius":
            celsius = value
        elif from_unit == "Fahrenheit":
            celsius = (value - 32.0) * 5.0 / 9.0
        elif from_unit == "Kelvin":
            celsius = value - 273.15
        else:
            raise ConversionError("Unidad de temperatura no soportada.")

        if to_unit == "Celsius":
            result = celsius
        elif to_unit == "Fahrenheit":
            result = (celsius * 9.0 / 5.0) + 32.0
        elif to_unit == "Kelvin":
            result = celsius + 273.15
        else:
            raise ConversionError("Unidad de temperatura no soportada.")

        self._ensure_finite(result)
        return result

    def _convert_currency(
        self,
        value: float,
        from_unit: str,
        to_unit: str,
        currency_rates: dict[str, float],
    ) -> float:
        """Convert currencies using rates normalized to PEN."""
        if from_unit not in currency_rates or to_unit not in currency_rates:
            raise ConversionError("No hay tasas disponibles para la moneda seleccionada.")
        value_in_pen = value / currency_rates[from_unit]
        result = value_in_pen * currency_rates[to_unit]
        self._ensure_finite(result)
        return result

    def _ensure_finite(self, value: float) -> None:
        """Validate that a calculated value is finite."""
        if not isfinite(value):
            raise ConversionError("El resultado excede el rango permitido.")

