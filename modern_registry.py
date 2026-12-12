from __future__ import annotations

import csv
import io
import json
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


class Serializer:
    _registry: dict[str, type[Serializer]] = {}

    def __init_subclass__(cls, format_name: str = "", **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        key = format_name.strip().lower() if format_name else cls.__name__.lower().replace("serializer", "")
        cls._registry[key] = cls
        print(f"[Registry] Зареєстровано: '{key}' -> {cls.__name__}")

    @classmethod
    def get(cls, format_name: str) -> Serializer:
        key = format_name.lower()
        serializer_cls = cls._registry.get(key)
        if serializer_cls is None:
            available = list(cls._registry.keys())
            raise ValueError(f"Невідомий формат: '{format_name}'. Доступні: {available}")
        return serializer_cls()

    def serialize(self, data: object) -> str:
        raise NotImplementedError


class JSONSerializer(Serializer, format_name="json"):
    def serialize(self, data: object) -> str:
        return json.dumps(data, ensure_ascii=False, indent=2)


class CSVSerializer(Serializer, format_name="csv"):
    def serialize(self, data: list[dict[str, Any]]) -> str:
        if not data:
            return ""
        output = io.StringIO()
        fieldnames = list(data[0].keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
        return output.getvalue().rstrip("\n")


class YAMLSerializer(Serializer):
    def serialize(self, data: object) -> str:
        if yaml is not None:
            return yaml.safe_dump(data, allow_unicode=True, sort_keys=False).strip()
        lines: list[str] = []
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    first = True
                    for k, v in item.items():
                        prefix = "- " if first else "  "
                        lines.append(f"{prefix}{k}: {v}")
                        first = False
                else:
                    lines.append(f"- {item}")
        return "\n".join(lines)


if __name__ == "__main__":
    print("Реєстр:", Serializer._registry)

    data = [
        {"name": "Іван", "age": 30},
        {"name": "Марія", "age": 25},
    ]

    print("\n--- JSON ---")
    print(Serializer.get("json").serialize(data))

    print("\n--- CSV ---")
    print(Serializer.get("csv").serialize(data))

    print("\n--- YAML ---")
    print(Serializer.get("yaml").serialize(data))

    print("\n--- Невідомий формат ---")
    try:
        Serializer.get("xml")
    except ValueError as exc:
        print(f"ValueError: {exc}")