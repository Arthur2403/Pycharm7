from __future__ import annotations

import re
from typing import Any


class Field:
    pass


class ModelMeta(type):
    _registry: dict[str, type] = {}

    def __new__(
        mcs,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
    ) -> type:
        is_base = not any(b is not object for b in bases)
        abstract = namespace.get("abstract", False)

        if not is_base and not abstract:
            fields = {k: v for k, v in namespace.items() if isinstance(v, Field)}
            if not fields:
                raise TypeError(f"Модель '{name}' не має жодного поля Field")

        if "__tablename__" not in namespace:
            snake = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
            namespace["__tablename__"] = snake

        cls = super().__new__(mcs, name, bases, namespace)
        mcs._registry[name] = cls
        return cls

    def __init__(
        cls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
    ) -> None:
        super().__init__(name, bases, namespace)
        print(f"[ModelMeta] Зареєстровано: {name} -> таблиця '{cls.__tablename__}'")


class Model(metaclass=ModelMeta, abstract=True):
    pass


class User(Model):
    id = Field()
    username = Field()
    email = Field()


class Article(Model):
    id = Field()
    title = Field()
    content = Field()


class AbstractBase(Model, abstract=True):
    pass


if __name__ == "__main__":
    print("Реєстр:", ModelMeta._registry)

    user = User()
    article = Article()
    print("Екземпляри:", user, article)

    registered_user_cls = ModelMeta._registry["User"]
    registered_user = registered_user_cls()
    print("З реєстру:", registered_user)

    try:
        class BadModel(Model):
            pass
    except TypeError as exc:
        print(f"TypeError: {exc}")