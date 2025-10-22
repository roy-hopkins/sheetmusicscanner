# Azure OpenAI Configuration Guide

## Problem: 404 DeploymentNotFound Error

If you see this error:
```
LLM extraction failed: 404 Client Error: DeploymentNotFound for url: 
https://sheetmusicmetadataai.openai.azure.com/openai/deployments/gpt-4/chat/completions...
```

This means the **deployment name** doesn't match what's configured in your Azure OpenAI resource.

## Solution

### Step 1: Find Your Deployment Name in Azure Portal

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to your Azure OpenAI resource (e.g., "sheetmusicmetadataai")
3. Click on **"Model deployments"** or **"Deployments"** in the left menu
4. Look at the **"Deployment name"** column
5. **Copy the exact deployment name** (case-sensitive!)

Common deployment names:
- `gpt-4o-mini`
- `gpt-4o`
- `gpt-35-turbo`
- `gpt-4`
- Custom names you created (e.g., `my-gpt4-deployment`)

### Step 2: Set the Environment Variable

**In PowerShell:**
```powershell
# Replace 'your-actual-deployment-name' with the name from Azure Portal
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', 'your-actual-deployment-name', 'User')
```

**Example** (if your deployment is named `gpt-4o-mini`):
```powershell
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', 'gpt-4o-mini', 'User')
```

### Step 3: Restart PowerShell

Close and reopen your PowerShell terminal (or open a new one) to load the new environment variable.

### Step 4: Verify Configuration

**Check all three environment variables are set:**
```powershell
# Should show your Azure endpoint URL
$env:AZURE_OPENAI_ENDPOINT

# Should show your API key
$env:AZURE_OPENAI_KEY

# Should show your deployment name
$env:AZURE_OPENAI_DEPLOYMENT
```

**Example output:**
```
PS> $env:AZURE_OPENAI_ENDPOINT
https://sheetmusicmetadataai.openai.azure.com/

PS> $env:AZURE_OPENAI_KEY
abc123...xyz789

PS> $env:AZURE_OPENAI_DEPLOYMENT
gpt-4o-mini
```

### Step 5: Test the Application

```powershell
python sheet_music_scanner.py
```

Now when you scan the first page, you should see in the console:

```
🔧 Azure OpenAI Configuration:
  Endpoint: https://sheetmusicmetadataai.openai.azure.com/
  Deployment: gpt-4o-mini
  API Key: **********xyz789

📝 Azure OpenAI prompt:
Analyze this OCR text from sheet music...

🌐 Calling Azure OpenAI API...
  URL: https://sheetmusicmetadataai.openai.azure.com/openai/deployments/gpt-4o-mini/chat/completions?api-version=2024-02-15-preview

🤖 AI Metadata Extraction:
  Title: Skyliner
  Composer: Charlie Barnet
  ...
```

## Complete Azure OpenAI Setup Checklist

- [ ] **AZURE_OPENAI_ENDPOINT** - Your Azure OpenAI endpoint URL
  - Format: `https://your-resource-name.openai.azure.com/`
  - Find in: Azure Portal → Your OpenAI Resource → "Keys and Endpoint"

- [ ] **AZURE_OPENAI_KEY** - Your API key
  - Find in: Azure Portal → Your OpenAI Resource → "Keys and Endpoint" → Key 1 or Key 2

- [ ] **AZURE_OPENAI_DEPLOYMENT** - Your deployment name (case-sensitive!)
  - Find in: Azure Portal → Your OpenAI Resource → "Model deployments"
  - **This is what was missing/incorrect!**

## Common Issues

### Issue 1: 404 DeploymentNotFound
**Cause**: Deployment name doesn't match Azure configuration  
**Solution**: Set `AZURE_OPENAI_DEPLOYMENT` to exact deployment name from Azure Portal

### Issue 2: 401 Unauthorized
**Cause**: Invalid or missing API key  
**Solution**: Verify `AZURE_OPENAI_KEY` is set correctly

### Issue 3: Environment variables not loading
**Cause**: PowerShell terminal not restarted after setting variables  
**Solution**: Close and reopen PowerShell, then verify with `$env:AZURE_OPENAI_DEPLOYMENT`

### Issue 4: Wrong endpoint URL
**Cause**: Endpoint URL has extra slashes or wrong format  
**Solution**: 
- **Correct**: `https://your-resource.openai.azure.com/`
- **Wrong**: `https://your-resource.openai.azure.com//` (extra slash)
- **Wrong**: `https://your-resource.openai.azure.com` (missing trailing slash)

## Recommended Deployment Models

For metadata extraction (ordered by cost, cheapest first):

1. **gpt-4o-mini** - Best choice! Fast, cheap ($0.0001 per sheet)
2. **gpt-35-turbo** - Good, slightly more expensive
3. **gpt-4o** - Overkill but very accurate
4. **gpt-4** - Expensive, not needed for this task

## Quick Test Commands

**Set all three variables at once:**
```powershell
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_ENDPOINT', 'https://your-resource.openai.azure.com/', 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_KEY', 'your-api-key', 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', 'gpt-4o-mini', 'User')
```

**Verify all set:**
```powershell
Write-Host "Endpoint: $env:AZURE_OPENAI_ENDPOINT"
Write-Host "Key: $($env:AZURE_OPENAI_KEY.Substring(0,10))..."
Write-Host "Deployment: $env:AZURE_OPENAI_DEPLOYMENT"
```

**Clear all (if you need to start over):**
```powershell
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_ENDPOINT', $null, 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_KEY', $null, 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', $null, 'User')
```

## Alternative: Use OpenAI Instead

If Azure OpenAI is giving you trouble, you can use OpenAI directly (simpler setup):

```powershell
# Clear Azure variables
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_ENDPOINT', $null, 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_KEY', $null, 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', $null, 'User')

# Set OpenAI key instead
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'sk-...', 'User')
```

Get an OpenAI API key at: https://platform.openai.com/api-keys

## Status

**IMPROVED** ✅ 

The code now:
- Changed default deployment from `gpt-4` to `gpt-4o-mini` (more common)
- Added configuration validation
- Shows detailed Azure configuration in console
- Shows the full URL being called
- Better error messages

**Next step**: Set the `AZURE_OPENAI_DEPLOYMENT` environment variable to your actual deployment name from Azure Portal!
