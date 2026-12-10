from app.ingestion.openapi_parser import OpenAPIParser
from app.ingestion.endpoint_extractor import EndpointExtractor

specification = OpenAPIParser.parse("data/sample_openapi.yaml")
endpoints = EndpointExtractor.extract(specification)

print("Endpoint Extraction Successful!")
print("Total Endpoints:", len(endpoints))

for endpoint in endpoints:
    print("\nMethod:", endpoint["method"])
    print("Path:", endpoint["path"])
    print("Summary:", endpoint["summary"])
    print("Operation ID:", endpoint["operation_id"])
    print("Responses:", list(endpoint["responses"].keys()))
