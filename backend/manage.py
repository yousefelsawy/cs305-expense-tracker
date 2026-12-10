#!/usr/bin/env python
"""Django's command-line utility for administrative tasks.

Run it through the project virtual environment, from the ``backend`` folder:

    ..\\.venv\\Scripts\\python manage.py runserver
"""
import os
import sys


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Activate the project virtual environment first "
            r"(..\.venv\Scripts\Activate.ps1)."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
