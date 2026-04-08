"""Controller layer that coordinates the GUI, models, and services."""

from __future__ import annotations

from typing import Any

from src.models.converter import ConversionError, UnitConverter
from src.models.unit import CATEGORIES
from src.services.currency_service import CurrencyService
from src.services.history_service import HistoryService


class AppController:
    """Coordinates user actions between the view and conversion services."""

    def __init__(self, view: Any) -> None:
        """Initialize controller dependencies and attach a view instance."""
        self.view = view
        self.converter = UnitConverter()
        self.currency_service = CurrencyService()
        self.history_service = HistoryService()
        self.category_key = "currency"
        self.from_unit = "PEN"
        self.to_unit = "USD"
        self.currency_rates = self.currency_service.load_rates()
        self._last_history_signature = ""

    def start(self) -> None:
        """Load initial state into the view and trigger the first conversion."""
        self.view.set_categories(CATEGORIES)
        self.view.set_category(self.category_key, CATEGORIES[self.category_key])
        self.view.set_rate_status(self.currency_service.updated_at, self.currency_service.source)
        self.view.render_history(self.history_service.load())
        self.convert_current()

    def change_category(self, category_key: str) -> None:
        """Switch the active category and reset unit selectors."""
        self.category_key = category_key
        category = CATEGORIES[category_key]
        if category_key == "currency":
            self.from_unit = "PEN"
            self.to_unit = "USD"
        else:
            self.from_unit = category.units[0]
            self.to_unit = category.units[1] if len(category.units) > 1 else category.units[0]
        self.view.set_category(category_key, category)
        self.convert_current()

    def update_units(self, from_unit: str, to_unit: str) -> None:
        """Store selected units and recompute the current result."""
        self.from_unit = from_unit
        self.to_unit = to_unit
        self.convert_current()

    def convert_current(self) -> None:
        """Convert the current input value and update the output widgets."""
        raw_value = self.view.get_input_value().strip()
        if not raw_value:
            self.view.set_result("", "")
            return

        try:
            value = float(raw_value.replace(",", "."))
            result = self.converter.convert(
                value=value,
                from_unit=self.from_unit,
                to_unit=self.to_unit,
                category_key=self.category_key,
                currency_rates=self.currency_rates,
            )
        except ValueError:
            self.view.set_error("Ingresa un valor numérico válido.")
            return
        except ConversionError as exc:
            self.view.set_error(str(exc))
            return

        formatted = self.format_number(result)
        self.view.set_result(formatted, "Conversión lista")
        self._store_history(raw_value, formatted)

    def swap_units(self) -> None:
        """Swap source and destination units, then recompute."""
        self.from_unit, self.to_unit = self.to_unit, self.from_unit
        self.view.set_unit_values(self.from_unit, self.to_unit)
        self.view.animate_swap()
        self.convert_current()

    def copy_result(self) -> None:
        """Copy the visible result to the clipboard."""
        result = self.view.get_result_value()
        if not result:
            self.view.set_error("No hay resultado para copiar.")
            return
        self.view.copy_to_clipboard(result)
        self.view.set_result(result, "Resultado copiado al portapapeles")

    def refresh_rates(self) -> None:
        """Refresh currency rates manually and update the status label."""
        try:
            self.currency_rates = self.currency_service.refresh_rates()
            self.view.set_rate_status(self.currency_service.updated_at, self.currency_service.source)
            self.view.set_result(self.view.get_result_value(), "Tasas actualizadas")
        except Exception as exc:
            self.currency_rates = self.currency_service.load_rates()
            self.view.set_rate_status(self.currency_service.updated_at, self.currency_service.source)
            self.view.set_error(f"No se pudo actualizar API; usando {self.currency_service.source}.")
        self.convert_current()

    def filter_units(self, query: str) -> None:
        """Filter unit selectors for the active category."""
        units = CATEGORIES[self.category_key].units
        normalized = query.strip().lower()
        matches = [unit for unit in units if normalized in unit.lower()]
        self.view.update_unit_options(matches or list(units))

    def _store_history(self, raw_value: str, formatted_result: str) -> None:
        """Persist a conversion only when it differs from the last stored one."""
        signature = f"{self.category_key}|{raw_value}|{self.from_unit}|{self.to_unit}|{formatted_result}"
        if signature == self._last_history_signature:
            return
        self._last_history_signature = signature
        category = CATEGORIES[self.category_key]
        history = self.history_service.add(
            {
                "category": category.name,
                "from": f"{raw_value} {self.from_unit}",
                "to": f"{formatted_result} {self.to_unit}",
            }
        )
        self.view.render_history(history)

    def format_number(self, value: float) -> str:
        """Format numbers for compact display without hiding precision."""
        if abs(value) >= 1_000_000 or (0 < abs(value) < 0.0001):
            return f"{value:.8e}"
        return f"{value:,.8f}".rstrip("0").rstrip(".")

