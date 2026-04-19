# Set paths relative to this script's location
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$djangoSchemaPath = Join-Path $scriptDir "django_schema.json"
$cleanedSchemaPath = Join-Path $scriptDir "cleaned_schema.json"
$schemaGraphqlPath = Join-Path $scriptDir "schema.graphql"

Write-Host "Converting Django REST to GraphQL..."

# Download Django REST API schema
try {
    Write-Host "Downloading API schema from Django server..."
    Invoke-WebRequest -Uri "http://localhost:8000/api/schema/" -Headers @{"Accept"="application/json"} -OutFile $djangoSchemaPath
    Write-Host "Schema downloaded successfully"
} catch {
    Write-Host "Error downloading schema: $_"
    exit 1
}

# Install dependencies 
if (-not (Test-Path (Join-Path $scriptDir "node_modules"))) {
    Write-Host "Installing dependencies..."
    npm install
}

# Clean the schema
Write-Host "Cleaning schema..."
try {
    node clean_schema.js
    Write-Host "Schema cleaned successfully"
} catch {
    Write-Host "Error cleaning schema: $_"
    exit 1
}

# Convert to GraphQL
Write-Host "Converting to GraphQL..."
try {
    npx openapi-to-graphql-cli cleaned_schema.json --save schema.graphql
    if (-not (Test-Path $schemaGraphqlPath)) {
        throw "Conversion failed: schema.graphql not found"
    }
    Write-Host "Conversion completed successfully"
} catch {
    Write-Host "Error during conversion: $_"
    exit 1
}


Write-Host "Starting GraphQL server..."
try {
    npm start
} catch {
    Write-Host "Error starting GraphQL server: $_"
    exit 1
}