# Reel Processing API - PowerShell Test Script
# 
# Usage:
#   1. Set your API key in the $API_KEY variable below
#   2. Run each section step by step, or run the entire script
#   3. Copy the REEL_ID from the output and use it in subsequent commands

# Configuration
$API_KEY = $env:API_KEY
$BASE_URL = "http://localhost:5000"

if (-not $API_KEY) {
    Write-Host "ERROR: API_KEY environment variable not set!" -ForegroundColor Red
    Write-Host "Please set it with: `$env:API_KEY = 'your-api-key-here'" -ForegroundColor Yellow
    exit 1
}

Write-Host "=== Reel Processing API Test ===" -ForegroundColor Cyan
Write-Host "Base URL: $BASE_URL" -ForegroundColor Gray
Write-Host ""

# Test 1: Check API is running
Write-Host "1. Testing Root Endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/" -Method GET
    $result = $response.Content | ConvertFrom-Json
    Write-Host "✓ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "  Message: $($result.message), Version: $($result.version)" -ForegroundColor Gray
} catch {
    Write-Host "✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 2: Add a reel
Write-Host "2. Adding a new reel..." -ForegroundColor Yellow
$addReelBody = @{
    url = "https://instagram.com/reel/test123"
    user_id = "test_user"
    video_path = "C:/path/to/video.mp4"
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest `
        -Uri "$BASE_URL/api/v1/reel/add" `
        -Method POST `
        -Headers @{"x-api-key"=$API_KEY} `
        -ContentType "application/json" `
        -Body $addReelBody
    
    $result = $response.Content | ConvertFrom-Json
    $REEL_ID = $result.reel_id
    
    Write-Host "✓ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "  Reel ID: $REEL_ID" -ForegroundColor Cyan
    Write-Host "  Status: $($result.status)" -ForegroundColor Gray
} catch {
    Write-Host "✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 3: Get reel details
Write-Host "3. Retrieving reel details..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest `
        -Uri "$BASE_URL/api/v1/reel/$REEL_ID" `
        -Method GET `
        -Headers @{"x-api-key"=$API_KEY}
    
    $result = $response.Content | ConvertFrom-Json
    Write-Host "✓ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "  Reel ID: $($result.reel_id)" -ForegroundColor Gray
    Write-Host "  URL: $($result.url)" -ForegroundColor Gray
    Write-Host "  User ID: $($result.user_id)" -ForegroundColor Gray
    Write-Host "  Created: $($result.created_at)" -ForegroundColor Gray
    Write-Host "  Status: $($result.status)" -ForegroundColor Gray
} catch {
    Write-Host "✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""

# Test 4: Process reel (only if video_path exists)
Write-Host "4. Processing reel (skip if no real video)..." -ForegroundColor Yellow
Write-Host "  Note: This will fail if the video_path doesn't exist" -ForegroundColor Gray
Write-Host "  To test with real video, update the video_path above" -ForegroundColor Gray

# Uncomment below to test processing (requires valid video file)
<#
$processBody = @{
    reel_id = $REEL_ID
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest `
        -Uri "$BASE_URL/api/v1/reel/process" `
        -Method POST `
        -Headers @{"x-api-key"=$API_KEY} `
        -ContentType "application/json" `
        -Body $processBody
    
    $result = $response.Content | ConvertFrom-Json
    Write-Host "✓ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "  Summary: $($result.summary)" -ForegroundColor Gray
    Write-Host "  Keywords: $($result.keywords -join ', ')" -ForegroundColor Gray
    Write-Host "  Transcript: $($result.transcript.Substring(0, [Math]::Min(100, $result.transcript.Length)))..." -ForegroundColor Gray
} catch {
    Write-Host "✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
}
#>

Write-Host ""

# Test 5: Test authentication failure
Write-Host "5. Testing authentication (should fail)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest `
        -Uri "$BASE_URL/api/v1/reel/$REEL_ID" `
        -Method GET `
        -Headers @{"x-api-key"="wrong-key"}
    
    Write-Host "✗ Expected auth failure but got: $($response.StatusCode)" -ForegroundColor Red
} catch {
    if ($_.Exception.Response.StatusCode -eq 401) {
        Write-Host "✓ Authentication correctly rejected invalid key" -ForegroundColor Green
    } else {
        Write-Host "✗ Unexpected error: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "=== Tests Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Your Reel ID for manual testing: $REEL_ID" -ForegroundColor Cyan
