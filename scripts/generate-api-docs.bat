@echo off
REM API Documentation Generation Script (Windows)
REM Usage: generate-api-docs.bat [output-dir]

setlocal enabledelayedexpansion

if "%1"=="" (
    set OUTPUT_DIR=.\docs\api
) else (
    set OUTPUT_DIR=%1
)

if "%BACKEND_URL%"=="" set BACKEND_URL=http://localhost:8000

echo Generating API documentation...
echo Backend URL: %BACKEND_URL%
echo Output directory: %OUTPUT_DIR%

REM Create output directory
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

REM Check if backend is running
echo Checking if backend is accessible...
curl -f "%BACKEND_URL%/health/simple" >nul 2>&1
if !errorlevel! neq 0 (
    echo Backend is not accessible at %BACKEND_URL%
    echo Please start the backend service first:
    echo   docker-compose up -d backend
    exit /b 1
)

echo Backend is accessible

REM Download OpenAPI specification
echo Downloading OpenAPI specification...
curl -s "%BACKEND_URL%/api/v1/openapi.json" -o "%OUTPUT_DIR%\openapi.json"

if not exist "%OUTPUT_DIR%\openapi.json" (
    echo Failed to download OpenAPI specification
    exit /b 1
)

echo OpenAPI specification saved to %OUTPUT_DIR%\openapi.json

REM Generate HTML documentation using redoc-cli (if available)
where redoc-cli >nul 2>&1
if !errorlevel! equ 0 (
    echo Generating HTML documentation with redoc-cli...
    redoc-cli build "%OUTPUT_DIR%\openapi.json" --output "%OUTPUT_DIR%\api-docs.html"
    echo HTML documentation saved to %OUTPUT_DIR%\api-docs.html
) else (
    echo redoc-cli not found. Install with: npm install -g redoc-cli
)

REM Generate Postman collection (if available)
where openapi2postman >nul 2>&1
if !errorlevel! equ 0 (
    echo Generating Postman collection...
    openapi2postman -s "%OUTPUT_DIR%\openapi.json" -o "%OUTPUT_DIR%\postman-collection.json"
    echo Postman collection saved to %OUTPUT_DIR%\postman-collection.json
) else (
    echo openapi2postman not found. Install with: npm install -g openapi-to-postman
)

REM Create a simple HTML index
(
echo ^<!DOCTYPE html^>
echo ^<html lang="en"^>
echo ^<head^>
echo     ^<meta charset="UTF-8"^>
echo     ^<meta name="viewport" content="width=device-width, initial-scale=1.0"^>
echo     ^<title^>LMS API Documentation^</title^>
echo     ^<style^>
echo         body {
echo             font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
echo             max-width: 800px;
echo             margin: 0 auto;
echo             padding: 2rem;
echo             line-height: 1.6;
echo         }
echo         .header {
echo             text-align: center;
echo             margin-bottom: 2rem;
echo             padding-bottom: 1rem;
echo             border-bottom: 1px solid #eee;
echo         }
echo         .links {
echo             display: grid;
echo             grid-template-columns: repeat^(auto-fit, minmax^(250px, 1fr^)^);
echo             gap: 1rem;
echo             margin: 2rem 0;
echo         }
echo         .link-card {
echo             border: 1px solid #ddd;
echo             border-radius: 8px;
echo             padding: 1.5rem;
echo             text-decoration: none;
echo             color: inherit;
echo             transition: box-shadow 0.2s;
echo         }
echo         .link-card:hover {
echo             box-shadow: 0 4px 12px rgba^(0,0,0,0.1^);
echo         }
echo         .link-card h3 {
echo             margin: 0 0 0.5rem 0;
echo             color: #0066cc;
echo         }
echo         .link-card p {
echo             margin: 0;
echo             color: #666;
echo             font-size: 0.9rem;
echo         }
echo     ^</style^>
echo ^</head^>
echo ^<body^>
echo     ^<div class="header"^>
echo         ^<h1^>LMS API Documentation^</h1^>
echo         ^<p^>Learning Management System REST API^</p^>
echo     ^</div^>
echo     
echo     ^<div class="links"^>
echo         ^<a href="api-docs.html" class="link-card"^>
echo             ^<h3^>📖 API Documentation^</h3^>
echo             ^<p^>Complete API reference with interactive examples^</p^>
echo         ^</a^>
echo         
echo         ^<a href="openapi.json" class="link-card"^>
echo             ^<h3^>📋 OpenAPI Specification^</h3^>
echo             ^<p^>Machine-readable API specification in JSON format^</p^>
echo         ^</a^>
echo         
echo         ^<a href="postman-collection.json" class="link-card"^>
echo             ^<h3^>📮 Postman Collection^</h3^>
echo             ^<p^>Import into Postman for API testing^</p^>
echo         ^</a^>
echo         
echo         ^<a href="../API_DOCUMENTATION.md" class="link-card"^>
echo             ^<h3^>📚 Developer Guide^</h3^>
echo             ^<p^>Comprehensive guide with examples and best practices^</p^>
echo         ^</a^>
echo     ^</div^>
echo     
echo     ^<div style="margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #eee; text-align: center; color: #666; font-size: 0.9rem;"^>
echo         ^<p^>Generated on: ^<span id="timestamp"^>^</span^>^</p^>
echo     ^</div^>
echo     
echo     ^<script^>
echo         document.getElementById^('timestamp'^).textContent = new Date^(^).toLocaleString^(^);
echo     ^</script^>
echo ^</body^>
echo ^</html^>
) > "%OUTPUT_DIR%\index.html"

echo Documentation index created at %OUTPUT_DIR%\index.html

REM Copy markdown documentation
if exist "API_DOCUMENTATION.md" (
    copy "API_DOCUMENTATION.md" "%OUTPUT_DIR%\" >nul
    echo Copied API_DOCUMENTATION.md to output directory
)

echo.
echo API documentation generation completed!
echo.
echo Generated files:
echo   - %OUTPUT_DIR%\openapi.json ^(OpenAPI specification^)
echo   - %OUTPUT_DIR%\index.html ^(Documentation index^)
if exist "%OUTPUT_DIR%\api-docs.html" (
    echo   - %OUTPUT_DIR%\api-docs.html ^(HTML documentation^)
)
if exist "%OUTPUT_DIR%\postman-collection.json" (
    echo   - %OUTPUT_DIR%\postman-collection.json ^(Postman collection^)
)
echo.
echo To view the documentation:
echo   Open %OUTPUT_DIR%\index.html in your browser
echo   Or visit: %BACKEND_URL%/docs ^(interactive Swagger UI^)
echo   Or visit: %BACKEND_URL%/redoc ^(ReDoc documentation^)