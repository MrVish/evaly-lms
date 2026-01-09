#!/bin/bash

# API Documentation Generation Script
# Usage: ./generate-api-docs.sh [output-dir]

set -e

OUTPUT_DIR="${1:-./docs/api}"
BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"

echo "Generating API documentation..."
echo "Backend URL: $BACKEND_URL"
echo "Output directory: $OUTPUT_DIR"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Check if backend is running
echo "Checking if backend is accessible..."
if ! curl -f "$BACKEND_URL/health/simple" > /dev/null 2>&1; then
    echo "Backend is not accessible at $BACKEND_URL"
    echo "Please start the backend service first:"
    echo "  docker-compose up -d backend"
    exit 1
fi

echo "Backend is accessible"

# Download OpenAPI specification
echo "Downloading OpenAPI specification..."
curl -s "$BACKEND_URL/api/v1/openapi.json" > "$OUTPUT_DIR/openapi.json"

if [ ! -s "$OUTPUT_DIR/openapi.json" ]; then
    echo "Failed to download OpenAPI specification"
    exit 1
fi

echo "OpenAPI specification saved to $OUTPUT_DIR/openapi.json"

# Generate HTML documentation using redoc-cli (if available)
if command -v redoc-cli >/dev/null 2>&1; then
    echo "Generating HTML documentation with redoc-cli..."
    redoc-cli build "$OUTPUT_DIR/openapi.json" --output "$OUTPUT_DIR/api-docs.html"
    echo "HTML documentation saved to $OUTPUT_DIR/api-docs.html"
else
    echo "redoc-cli not found. Install with: npm install -g redoc-cli"
fi

# Generate Postman collection (if newman is available)
if command -v openapi2postman >/dev/null 2>&1; then
    echo "Generating Postman collection..."
    openapi2postman -s "$OUTPUT_DIR/openapi.json" -o "$OUTPUT_DIR/postman-collection.json"
    echo "Postman collection saved to $OUTPUT_DIR/postman-collection.json"
else
    echo "openapi2postman not found. Install with: npm install -g openapi-to-postman"
fi

# Create a simple HTML index
cat > "$OUTPUT_DIR/index.html" << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LMS API Documentation</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            line-height: 1.6;
        }
        .header {
            text-align: center;
            margin-bottom: 2rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #eee;
        }
        .links {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin: 2rem 0;
        }
        .link-card {
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 1.5rem;
            text-decoration: none;
            color: inherit;
            transition: box-shadow 0.2s;
        }
        .link-card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .link-card h3 {
            margin: 0 0 0.5rem 0;
            color: #0066cc;
        }
        .link-card p {
            margin: 0;
            color: #666;
            font-size: 0.9rem;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>LMS API Documentation</h1>
        <p>Learning Management System REST API</p>
    </div>
    
    <div class="links">
        <a href="api-docs.html" class="link-card">
            <h3>📖 API Documentation</h3>
            <p>Complete API reference with interactive examples</p>
        </a>
        
        <a href="openapi.json" class="link-card">
            <h3>📋 OpenAPI Specification</h3>
            <p>Machine-readable API specification in JSON format</p>
        </a>
        
        <a href="postman-collection.json" class="link-card">
            <h3>📮 Postman Collection</h3>
            <p>Import into Postman for API testing</p>
        </a>
        
        <a href="../API_DOCUMENTATION.md" class="link-card">
            <h3>📚 Developer Guide</h3>
            <p>Comprehensive guide with examples and best practices</p>
        </a>
    </div>
    
    <div style="margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #eee; text-align: center; color: #666; font-size: 0.9rem;">
        <p>Generated on: <span id="timestamp"></span></p>
    </div>
    
    <script>
        document.getElementById('timestamp').textContent = new Date().toLocaleString();
    </script>
</body>
</html>
EOF

echo "Documentation index created at $OUTPUT_DIR/index.html"

# Copy markdown documentation
if [ -f "API_DOCUMENTATION.md" ]; then
    cp "API_DOCUMENTATION.md" "$OUTPUT_DIR/"
    echo "Copied API_DOCUMENTATION.md to output directory"
fi

echo ""
echo "API documentation generation completed!"
echo ""
echo "Generated files:"
echo "  - $OUTPUT_DIR/openapi.json (OpenAPI specification)"
echo "  - $OUTPUT_DIR/index.html (Documentation index)"
if [ -f "$OUTPUT_DIR/api-docs.html" ]; then
    echo "  - $OUTPUT_DIR/api-docs.html (HTML documentation)"
fi
if [ -f "$OUTPUT_DIR/postman-collection.json" ]; then
    echo "  - $OUTPUT_DIR/postman-collection.json (Postman collection)"
fi
echo ""
echo "To view the documentation:"
echo "  Open $OUTPUT_DIR/index.html in your browser"
echo "  Or visit: $BACKEND_URL/docs (interactive Swagger UI)"
echo "  Or visit: $BACKEND_URL/redoc (ReDoc documentation)"