class ConfigToolError(Exception):
    """Базовая ошибка инструмента."""


class ConfigSyntaxError(ConfigToolError):
    """Синтаксическая ошибка входного файла."""


class ConfigSemanticError(ConfigToolError):
    """Семантическая ошибка (необъявленная константа, циклы)."""
