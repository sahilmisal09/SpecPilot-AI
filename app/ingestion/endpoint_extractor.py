class EndpointExtractor:
    HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head", "trace"}

    @classmethod
    def extract(cls, specification: dict) -> list:
        endpoints = []
        for path, methods in specification.get("paths", {}).items():
            for method, details in methods.items():
                if method.lower() not in cls.HTTP_METHODS or not isinstance(details, dict):
                    continue
                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "operation_id": details.get("operationId"),
                    "tags": details.get("tags", []),
                    "parameters": details.get("parameters", []),
                    "request_body": details.get("requestBody"),
                    "responses": details.get("responses", {})
                })
        return endpoints
