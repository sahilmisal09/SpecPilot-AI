from app.ingestion.openapi_parser import OpenAPIParser


file_path = "data/sample_openapi.yaml"

try:
    specification = OpenAPIParser.parse(file_path)

    print("OpenAPI specification loaded successfully!")
    print("API Title:", specification["info"]["title"])
    print("OpenAPI Version:", specification["openapi"])
    print("Available Paths:")

    for path in specification["paths"]:
        print("-", path)

except Exception as error:
    print("Error:", error)
