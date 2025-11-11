# URL Support Guide for path_template.py

## Overview

The `path_template.py` tool now supports downloading SVG files from URLs, including complex URLs with query parameters like Amazon S3 presigned URLs.

## The Problem

Previously, attempting to use a URL with query parameters would fail due to two issues:

1. **Shell Parsing**: The `&` character in URLs was interpreted by the shell as a job control operator, splitting the command into multiple background jobs
2. **No URL Support**: The underlying code only supported local file paths

### Example of the Original Issue

```bash
# This would fail with shell parsing errors:
python path_template.py create http://localhost:9000/general/shapes/abc.svg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=admin output.json 640 640

# Output:
[1] 40904
[2] 40905
❌ Usage: create
```

## The Solution

### 1. URL Download Support

The code now automatically detects URLs and downloads them to temporary files:

```python
def handle_file_or_url(file_path):
    """
    Gère à la fois les fichiers locaux et les URLs.
    
    Returns:
        tuple: (chemin_fichier_local, est_temporaire)
    """
    if is_url(file_path):
        temp_path = download_url_to_temp(file_path)
        return temp_path, True
    return file_path, False
```

### 2. Proper Shell Quoting

URLs with special characters must be quoted to prevent shell interpretation:

```bash
# ✅ CORRECT - URL is quoted
python path_template.py create "http://example.com/shape.svg?token=abc&user=xyz" output.json 640 640

# ❌ INCORRECT - Shell will misinterpret the & character
python path_template.py create http://example.com/shape.svg?token=abc&user=xyz output.json 640 640
```

## Usage Examples

### Local File (still works as before)
```bash
python path_template.py create fin.svg fin_template.json 640 640
```

### Simple URL
```bash
python path_template.py create "http://example.com/shapes/fin.svg" fin_template.json 640 640
```

### S3 Presigned URL with Query Parameters
```bash
python path_template.py create \
  "http://localhost:9000/general/shapes/abc.svg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=admin%2F20251110%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20251110T051930Z&X-Amz-Expires=604800&X-Amz-SignedHeaders=host&X-Amz-Signature=bb52270035e7d0c48bf24139aec165a905b8e45ab68a45423856c2e1c1e8914d" \
  templates/fin.json 640 640
```

### Using from Python Code
```python
from path_template import PathConfigTemplate

# Works transparently with URLs
url = "http://example.com/shape.svg?token=xyz"
template = PathConfigTemplate.from_svg(url, 640, 640)
template.save('output.json')
```

## Technical Details

### Supported URL Schemes
- `http://`
- `https://`

### Features
- **Automatic Detection**: URLs are automatically detected by the `is_url()` function
- **Temporary File Management**: Downloaded files are stored in system temp directory with proper cleanup
- **Timeout Protection**: Downloads have a 30-second timeout to prevent hanging
- **Extension Detection**: File extension is extracted from URL path (ignoring query parameters)
- **Proper Cleanup**: Temporary files are cleaned up using try/finally blocks

### Modified Functions

The following functions in `path_extractor.py` now support URLs:
- `extract_from_svg()` - Extracts path points from SVG
- `extract_from_png()` - Extracts path points from PNG/JPG
- `extract_svg_colors()` - Extracts color information
- `extract_svg_viewbox()` - Extracts viewBox dimensions

### Dependencies

The URL support requires the `requests` library, which is already available in the environment.

## Testing

### Run the Comprehensive Test Suite
```bash
python3 test_path_template_url.py
```

This tests:
1. URLs with query parameters (S3 presigned URL simulation)
2. Simple URLs without query parameters
3. Local file paths (regression test)

### Run the Demonstration
```bash
python3 demo_url_fix.py
```

Shows practical examples of the URL support in action.

## Security Considerations

### CodeQL Analysis
The implementation has been analyzed with CodeQL and found no security vulnerabilities.

### Best Practices
1. **Always validate URLs**: Only download from trusted sources
2. **Use HTTPS**: When possible, use HTTPS URLs for secure transmission
3. **Timeout Protection**: Downloads automatically timeout after 30 seconds
4. **Temporary File Cleanup**: All temporary files are automatically cleaned up

## Troubleshooting

### Issue: Shell interprets & as job control operator
**Solution**: Quote the entire URL
```bash
# Wrong
python path_template.py create http://example.com?a=1&b=2 out.json 640 640

# Right
python path_template.py create "http://example.com?a=1&b=2" out.json 640 640
```

### Issue: Download timeout
**Solution**: The default timeout is 30 seconds. For slow connections, you may need to download the file manually first.

### Issue: SSL certificate errors
**Solution**: Ensure the URL uses a valid SSL certificate, or download the file manually if using self-signed certificates.

## Migration Guide

If you have existing scripts or workflows, here's what you need to know:

### No Changes Required for Local Files
```bash
# Still works exactly the same
python path_template.py create fin.svg output.json 640 640
```

### New: URL Support
```bash
# Simply quote the URL and it works!
python path_template.py create "http://example.com/fin.svg" output.json 640 640
```

### In Python Code
```python
# Both work transparently
template1 = PathConfigTemplate.from_svg('local_file.svg', 640, 640)
template2 = PathConfigTemplate.from_svg('http://example.com/shape.svg', 640, 640)
```

## Performance Considerations

- **Network Latency**: Downloads add network latency to the operation
- **File Size**: Large SVG files may take longer to download
- **Temporary Storage**: Downloaded files use system temporary directory space
- **Automatic Cleanup**: Temporary files are cleaned up immediately after use

## Related Files

- `docs/path_extractor.py` - Core extraction logic with URL support
- `path_template.py` - Template creation tool
- `test_path_template_url.py` - Comprehensive URL handling tests
- `demo_url_fix.py` - Demonstration script
- `test_url_handling.py` - URL parsing tests

## Credits

This fix addresses the issue reported where S3 presigned URLs with query parameters were failing due to shell parsing and lack of URL download support.
