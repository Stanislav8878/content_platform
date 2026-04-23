"""Точка входа для запуска команд управления Django-проектом."""
#!/usr/bin/env python
import os
import sys


def main():
    """Настраивает модуль конфигурации и передаёт управление командам Django."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
