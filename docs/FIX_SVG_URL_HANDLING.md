# Fix for SVG URL Handling with Query Parameters

## Problem
The whiteboard animator was failing to process SVG files from S3 presigned URLs that end with `.bin` and include query parameters (e.g., `?X-Amz-Algorithm=AWS4-HMAC-SHA256&...`).

### Error Example
```
Format détecté: .bin?x-amz-algorithm=aws4-hmac-sha256&amp;x-amz-credential=...
⚠️ Erreur lors de l'extraction SVG: Format non supporté: .bin?x-amz-algorithm=... (supportés: .svg, .png, .jpg)
```

## Root Causes
1. **File Extension Detection**: The `Path.suffix` method was extracting everything after the last dot, including URL query parameters
2. **Missing URL Handling**: The code didn't download URLs before attempting to extract SVG paths
3. **Binary Extension**: S3 URLs used `.bin` extension instead of `.svg`

## Solution

### Changes to `whiteboard_animator.py`
Added URL detection and download handling for `svg_path` parameter (lines 4327-4354):
- Detects when `svg_path` is a URL (starts with `http://` or `https://`)
- Downloads URL content to a temporary file with `.svg` suffix
- Passes the local temporary file path to `extract_path_points`
- Properly cleans up temporary files in all code paths (success, error, finally)

### Changes to `docs/path_extractor.py`
Improved extension detection to handle URLs with query parameters (lines 244-253):
- Added URL parsing using `urllib.parse.urlparse` and `unquote`
- Extracts the path component from URLs before determining file extension
- Falls back to regular Path handling for local files

## Technical Details

### URL Download Process
```python
if isinstance(svg_path, str) and (svg_path.startswith('http://') or svg_path.startswith('https://')):
    with tempfile.NamedTemporaryFile(delete=False, suffix='.svg') as tmp_file:
        svg_temp_file = tmp_file.name
        urllib.request.urlretrieve(svg_path, svg_temp_file)
    svg_path = svg_temp_file  # Use local path for extraction
```

### Extension Detection from URLs
```python
if isinstance(file_path, str) and (file_path.startswith('http://') or file_path.startswith('https://')):
    parsed_url = urlparse(file_path)
    path_component = unquote(parsed_url.path)
    ext = Path(path_component).suffix.lower()
```

## Testing

### Unit Test
Created `test_url_handling.py` to verify URL parsing logic:
- Tests extraction of file extensions from URLs with query parameters
- Tests regular file paths
- Tests simple URLs without query parameters

### Integration Test
The fix allows processing of S3 presigned URLs like:
```
http://localhost:9000/general/file.bin?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=...
```

## Benefits
1. **S3 Compatibility**: Works with S3 presigned URLs regardless of file extension
2. **Robust URL Handling**: Properly parses query parameters and extracts file extensions
3. **Resource Management**: Temporary files are always cleaned up
4. **Backward Compatible**: Local file paths continue to work as before

## Related Files
- `whiteboard_animator.py`: Main animation logic with URL download
- `docs/path_extractor.py`: SVG/PNG path extraction with URL support
- `test_url_handling.py`: Unit tests for URL parsing
- `examples/path_follow_predefined.json`: Example configuration with S3 URLs
