import json
from pathlib import Path

import yaml
from openapi_spec_validator import validate


class OpenAPIParser:
    @staticmethod
    def load_file(file_path: str) -> dict:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Specification file not found: {path}")

        extension = path.suffix.lower()

        with path.open("r", encoding="utf-8") as file:
            if extension == ".json":
                specification = json.load(file)
            elif extension in {".yaml", ".yml"}:
                specification = yaml.safe_load(file)
            else:
                raise ValueError("Only JSON and YAML files are supported.")

        if not isinstance(specification, dict):
            raise ValueError("OpenAPI specification must be a YAML or JSON object.")

        return specification

    @staticmethod
    def validate(specification: dict) -> bool:
        validate(specification)
        return True

    @classmethod
    def parse(cls, file_path: str) -> dict:
        specification = cls.load_file(file_path)
        cls.validate(specification)
        return specification
