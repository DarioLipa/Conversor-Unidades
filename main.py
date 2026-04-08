"""Application entry point for the CustomTkinter unit converter."""

from __future__ import annotations

from src.controllers.app_controller import AppController
from src.views.app_view import AppView


def main() -> None:
    """Create the MVC objects and start the desktop event loop."""
    view = AppView()
    controller = AppController(view)
    view.set_controller(controller)
    controller.start()
    view.mainloop()


if __name__ == "__main__":
    main()

