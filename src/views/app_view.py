"""CustomTkinter desktop interface for the DALI unit converter."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk

from src.config import (
    APP_SIZE,
    APP_TITLE,
    BLUE,
    BODY_FONT,
    ERROR,
    LIGHT_BG,
    LIGHT_PANEL_BG,
    NUMERIC_FONT,
    PANEL_BG,
    PRIMARY_BG,
    SECONDARY_BG,
    SUCCESS,
    TEXT_LIGHT,
    TEXT_MUTED,
    TITLE_FONT,
    VIOLET,
)
from src.models.unit import UnitCategory


class AppView(ctk.CTk):
    """Main application window and visual state manager."""

    def __init__(self) -> None:
        """Create the main window, widgets, and keyboard bindings."""
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title(APP_TITLE)
        self.geometry(APP_SIZE)
        self.minsize(980, 640)
        self.configure(fg_color=PRIMARY_BG)

        self.controller: Any | None = None
        self.category_buttons: dict[str, ctk.CTkButton] = {}
        self.current_units: list[str] = []
        self._animation_step = 0

        self._build_layout()
        self._bind_shortcuts()

    def set_controller(self, controller: Any) -> None:
        """Attach the controller used by UI event callbacks."""
        self.controller = controller

    def _build_layout(self) -> None:
        """Build the static shell with sidebar and conversion panel."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=250, fg_color=SECONDARY_BG, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self.sidebar,
            text="DALI",
            font=TITLE_FONT,
            text_color=BLUE,
        ).grid(row=0, column=0, padx=24, pady=(28, 4), sticky="w")
        ctk.CTkLabel(
            self.sidebar,
            text="AI / tech unit converter",
            font=BODY_FONT,
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, padx=24, pady=(0, 24), sticky="w")

        self.category_list = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.category_list.grid(row=2, column=0, padx=16, pady=0, sticky="nsew")

        self.theme_switch = ctk.CTkSwitch(
            self.sidebar,
            text="Modo claro",
            command=self.toggle_theme,
            progress_color=VIOLET,
            button_color=BLUE,
            font=BODY_FONT,
        )
        self.theme_switch.grid(row=3, column=0, padx=24, pady=24, sticky="w")

        self.main_panel = ctk.CTkFrame(self, fg_color=PRIMARY_BG, corner_radius=0)
        self.main_panel.grid(row=0, column=1, sticky="nsew")
        self.main_panel.grid_columnconfigure(0, weight=1)
        self.main_panel.grid_rowconfigure(4, weight=1)

        self.header = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.header.grid(row=0, column=0, padx=32, pady=(30, 12), sticky="ew")
        self.header.grid_columnconfigure(0, weight=1)

        self.category_title = ctk.CTkLabel(self.header, text="", font=TITLE_FONT, text_color=TEXT_LIGHT)
        self.category_title.grid(row=0, column=0, sticky="w")
        self.rate_status = ctk.CTkLabel(self.header, text="", font=BODY_FONT, text_color=TEXT_MUTED)
        self.rate_status.grid(row=1, column=0, sticky="w", pady=(4, 0))
        self.refresh_button = ctk.CTkButton(
            self.header,
            text="Actualizar tasas",
            width=150,
            fg_color=VIOLET,
            hover_color=BLUE,
            corner_radius=12,
            command=lambda: self.controller.refresh_rates() if self.controller else None,
        )
        self.refresh_button.grid(row=0, column=1, rowspan=2, sticky="e")

        self.converter_card = ctk.CTkFrame(self.main_panel, fg_color=PANEL_BG, corner_radius=18)
        self.converter_card.grid(row=1, column=0, padx=32, pady=16, sticky="ew")
        self.converter_card.grid_columnconfigure((0, 2), weight=1)

        self.input_value = ctk.CTkEntry(
            self.converter_card,
            placeholder_text="Valor origen",
            height=58,
            font=NUMERIC_FONT,
            border_color=VIOLET,
            corner_radius=12,
        )
        self.input_value.grid(row=0, column=0, padx=24, pady=(28, 12), sticky="ew")
        self.input_value.bind("<KeyRelease>", lambda _event: self.controller.convert_current() if self.controller else None)

        self.output_value = ctk.CTkEntry(
            self.converter_card,
            placeholder_text="Resultado",
            height=58,
            font=NUMERIC_FONT,
            border_color=BLUE,
            corner_radius=12,
            state="readonly",
        )
        self.output_value.grid(row=0, column=2, padx=24, pady=(28, 12), sticky="ew")

        self.from_option = ctk.CTkOptionMenu(
            self.converter_card,
            values=[],
            fg_color=SECONDARY_BG,
            button_color=VIOLET,
            button_hover_color=BLUE,
            corner_radius=12,
            command=lambda _value: self._notify_units_changed(),
        )
        self.from_option.grid(row=1, column=0, padx=24, pady=(0, 28), sticky="ew")

        self.swap_button = ctk.CTkButton(
            self.converter_card,
            text="⇄",
            width=70,
            height=58,
            font=("JetBrains Mono", 24, "bold"),
            fg_color=VIOLET,
            hover_color=BLUE,
            corner_radius=12,
            command=lambda: self.controller.swap_units() if self.controller else None,
        )
        self.swap_button.grid(row=0, column=1, rowspan=2, padx=4, pady=28)

        self.to_option = ctk.CTkOptionMenu(
            self.converter_card,
            values=[],
            fg_color=SECONDARY_BG,
            button_color=VIOLET,
            button_hover_color=BLUE,
            corner_radius=12,
            command=lambda _value: self._notify_units_changed(),
        )
        self.to_option.grid(row=1, column=2, padx=24, pady=(0, 28), sticky="ew")

        self.toolbar = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.toolbar.grid(row=2, column=0, padx=32, pady=(4, 8), sticky="ew")
        self.toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            self.toolbar,
            placeholder_text="Filtrar unidades...",
            height=42,
            corner_radius=12,
            border_color=VIOLET,
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.search_entry.bind("<KeyRelease>", lambda _event: self.controller.filter_units(self.search_entry.get()) if self.controller else None)

        self.copy_button = ctk.CTkButton(
            self.toolbar,
            text="Copiar resultado",
            width=150,
            fg_color=BLUE,
            hover_color=VIOLET,
            corner_radius=12,
            command=lambda: self.controller.copy_result() if self.controller else None,
        )
        self.copy_button.grid(row=0, column=1, sticky="e")

        self.status_label = ctk.CTkLabel(self.main_panel, text="", font=BODY_FONT, text_color=TEXT_MUTED)
        self.status_label.grid(row=3, column=0, padx=32, pady=(0, 8), sticky="w")

        self.history_frame = ctk.CTkScrollableFrame(self.main_panel, fg_color=PANEL_BG, corner_radius=18)
        self.history_frame.grid(row=4, column=0, padx=32, pady=(8, 32), sticky="nsew")
        ctk.CTkLabel(
            self.history_frame,
            text="Historial reciente",
            font=("JetBrains Mono", 18, "bold"),
            text_color=BLUE,
        ).grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")

    def _bind_shortcuts(self) -> None:
        """Register keyboard shortcuts for full keyboard support."""
        self.bind("<Control-l>", lambda _event: self.input_value.focus_set())
        self.bind("<Control-f>", lambda _event: self.search_entry.focus_set())
        self.bind("<Control-s>", lambda _event: self.controller.swap_units() if self.controller else None)
        self.bind("<Control-c>", lambda _event: self.controller.copy_result() if self.controller else None)
        self.bind("<Escape>", lambda _event: self.search_entry.delete(0, "end"))

    def set_categories(self, categories: dict[str, UnitCategory]) -> None:
        """Render sidebar category buttons."""
        for row, (key, category) in enumerate(categories.items()):
            button = ctk.CTkButton(
                self.category_list,
                text=f"{category.icon}  {category.name}",
                anchor="w",
                height=44,
                fg_color="transparent",
                hover_color=VIOLET,
                corner_radius=12,
                command=self._category_callback(key),
            )
            button.grid(row=row, column=0, padx=4, pady=5, sticky="ew")
            self.category_buttons[key] = button
        self.category_list.grid_columnconfigure(0, weight=1)

    def _category_callback(self, category_key: str) -> Callable[[], None]:
        """Create a stable callback for a sidebar category."""
        def callback() -> None:
            if self.controller:
                self.controller.change_category(category_key)

        return callback

    def set_category(self, category_key: str, category: UnitCategory) -> None:
        """Update title, unit selectors, and sidebar active state."""
        self.category_title.configure(text=f"{category.icon}  {category.name}")
        self.current_units = list(category.units)
        self.update_unit_options(self.current_units)
        from_unit = "PEN" if category_key == "currency" else category.units[0]
        to_unit = "USD" if category_key == "currency" else category.units[min(1, len(category.units) - 1)]
        self.set_unit_values(from_unit, to_unit)
        self.refresh_button.configure(state="normal" if category_key == "currency" else "disabled")
        for key, button in self.category_buttons.items():
            button.configure(fg_color=VIOLET if key == category_key else "transparent")
        self._animate_category_change()

    def update_unit_options(self, units: list[str]) -> None:
        """Update both option menus with filtered unit values."""
        values = units if units else self.current_units
        self.from_option.configure(values=values)
        self.to_option.configure(values=values)

    def set_unit_values(self, from_unit: str, to_unit: str) -> None:
        """Set source and destination option menu values."""
        self.from_option.set(from_unit)
        self.to_option.set(to_unit)

    def get_input_value(self) -> str:
        """Return the raw input string."""
        return self.input_value.get()

    def get_result_value(self) -> str:
        """Return the current output string."""
        return self.output_value.get()

    def set_result(self, value: str, message: str) -> None:
        """Render a successful conversion result and status message."""
        self.output_value.configure(state="normal")
        self.output_value.delete(0, "end")
        self.output_value.insert(0, value)
        self.output_value.configure(state="readonly")
        if message:
            self.status_label.configure(text=message, text_color=SUCCESS)

    def set_error(self, message: str) -> None:
        """Render a validation or conversion error."""
        self.status_label.configure(text=message, text_color=ERROR)
        self.output_value.configure(state="normal")
        self.output_value.delete(0, "end")
        self.output_value.configure(state="readonly")

    def set_rate_status(self, updated_at: str, source: str) -> None:
        """Display currency-rate cache/API status."""
        self.rate_status.configure(text=f"Tasas PEN · {source} · {updated_at}")

    def render_history(self, history: list[dict[str, Any]]) -> None:
        """Render the latest conversion records."""
        for widget in self.history_frame.winfo_children()[1:]:
            widget.destroy()
        if not history:
            ctk.CTkLabel(
                self.history_frame,
                text="Aún no hay conversiones.",
                text_color=TEXT_MUTED,
                font=BODY_FONT,
            ).grid(row=1, column=0, padx=16, pady=10, sticky="w")
            return
        for row, item in enumerate(history, start=1):
            text = f"{item.get('category', '')}: {item.get('from', '')} → {item.get('to', '')}"
            label = ctk.CTkLabel(self.history_frame, text=text, text_color=TEXT_LIGHT, font=BODY_FONT)
            label.grid(row=row, column=0, padx=16, pady=5, sticky="w")

    def copy_to_clipboard(self, value: str) -> None:
        """Copy text using the application clipboard."""
        self.clipboard_clear()
        self.clipboard_append(value)

    def animate_swap(self) -> None:
        """Play a short visual accent when units are swapped."""
        self.swap_button.configure(fg_color=BLUE, text="↔")
        self.after(140, lambda: self.swap_button.configure(fg_color=VIOLET, text="⇄"))

    def toggle_theme(self) -> None:
        """Switch between dark and light appearance modes."""
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("light")
            self.configure(fg_color=LIGHT_BG)
            self.main_panel.configure(fg_color=LIGHT_BG)
            self.converter_card.configure(fg_color=LIGHT_PANEL_BG)
            self.history_frame.configure(fg_color=LIGHT_PANEL_BG)
        else:
            ctk.set_appearance_mode("dark")
            self.configure(fg_color=PRIMARY_BG)
            self.main_panel.configure(fg_color=PRIMARY_BG)
            self.converter_card.configure(fg_color=PANEL_BG)
            self.history_frame.configure(fg_color=PANEL_BG)

    def _notify_units_changed(self) -> None:
        """Notify the controller after a unit selector change."""
        if self.controller:
            self.controller.update_units(self.from_option.get(), self.to_option.get())

    def _animate_category_change(self) -> None:
        """Run a subtle panel pulse to make category changes feel smooth."""
        colors = [SECONDARY_BG, PANEL_BG, "#1B2140", PANEL_BG]
        self._animation_step = 0

        def step() -> None:
            if self._animation_step >= len(colors):
                return
            self.converter_card.configure(fg_color=colors[self._animation_step])
            self._animation_step += 1
            self.after(45, step)

        step()

