# Gemini Vision API Integration

Automated screenshot analysis using Google Gemini API.

## Overview

This helper provides automated integration with Gemini's vision capabilities to analyze screenshots captured during website replication. It eliminates manual copy-paste workflows by directly sending image data to Gemini and parsing structured responses.

## Prerequisites

- Google Gemini API key (set as environment variable: `GEMINI_API_KEY`)
- Chrome DevTools MCP for screenshot capture
- Python 3.x with `google-genai` package

## Installation

```bash
pip install google-genai
export GEMINI_API_KEY="your-api-key-here"
```

## Core Functions

### 1. Screenshot Capture Strategy

**Priority-based screenshot capture** - Take only the most important screenshots to minimize API calls:

```javascript
// Strategy: Capture key scroll positions
const captureStrategy = {
  overview: { scroll: 0, fullPage: true },           // Initial state
  fold: { scroll: 800, fullPage: false },            // Below fold
  mid: { scroll: 'pageHeight * 0.5', fullPage: false }, // Middle
  bottom: { scroll: 'pageHeight - 1000', fullPage: false } // Near end
};
```

### 2. Gemini Analysis Functions

Each analysis type corresponds to a template from `templates/gemini-analysis.md`:

#### `analyzeOverview(imageData)`
- **Input:** Base64 encoded screenshot
- **Output:** Structured JSON with layout, animated elements, design patterns
- **Use:** Phase 1 - Initial page understanding

#### `compareScrollPositions(images[])`
- **Input:** Array of screenshots at different scroll positions
- **Output:** List of animated elements with change descriptions
- **Use:** Phase 2 - Animation detection

#### `extractComponents(imageData, sectionName)`
- **Input:** Screenshot of specific section
- **Output:** Component hierarchy as pseudo-code tree
- **Use:** Phase 6 - Code generation

#### `extractDesignTokens(imageData)`
- **Input:** Full page screenshot
- **Output:** Design system (colors, typography, spacing, effects)
- **Use:** Phase 4 - Style extraction

#### `verifyOutput(originalImage, generatedImage)`
- **Input:** Two screenshots for comparison
- **Output:** Differences and priority fixes
- **Use:** Post-generation verification

## Implementation Pattern

```python
from google import genai
from google.genai import types
import base64
import json

def analyze_with_gemini(image_path, prompt_template, model='gemini-2.0-flash-exp'):
    """
    Send screenshot to Gemini with structured prompt

    Args:
        image_path: Path to screenshot file
        prompt_template: One of the 5 templates from gemini-analysis.md
        model: Gemini model to use

    Returns:
        Parsed JSON response
    """
    with open(image_path, 'rb') as f:
        image_bytes = f.read()

    client = genai.Client(api_key=os.environ.get('GEMINI_API_KEY'))

    response = client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type='image/png'
            ),
            prompt_template
        ]
    )

    return parse_response(response.text)
```

## Usage in Workflow

### Phase 1: Initial Overview (Automated)

```
1. take_screenshot(fullPage: true) → save to capture/overview.png
2. Call: analyzeOverview('capture/overview.png')
3. Parse response → extract likely animated elements
4. Build initial watchList from Gemini's suggestions
```

### Phase 2: Animation Detection (Automated)

```
1. Capture strategic scroll positions:
   - take_screenshot at scroll 0 → scroll-0.png
   - take_screenshot at scroll 800 → scroll-800.png
   - take_screenshot at scroll pageHeight/2 → scroll-mid.png

2. Call: compareScrollPositions([scroll-0.png, scroll-800.png, scroll-mid.png])
3. Parse response → identify changed elements
4. Refine watchList based on actual visual changes
```

### Phase 4: Style Extraction (Automated)

```
1. Use existing overview.png
2. Call: extractDesignTokens('capture/overview.png')
3. Parse response → generate CSS custom properties
4. Save to data/design-tokens.json
```

### Phase 6: Verification (Optional)

```
1. Generate output and render locally
2. take_screenshot of generated version → generated-output.png
3. Call: verifyOutput('capture/overview.png', 'generated-output.png')
4. Parse response → list of fixes needed
```

## Response Parsing

Gemini responses should be structured JSON. Use this parser:

```python
def parse_response(text):
    """Extract JSON from Gemini response"""
    # Gemini may wrap JSON in markdown code blocks
    if '```json' in text:
        start = text.find('```json') + 7
        end = text.find('```', start)
        text = text[start:end].strip()
    elif '```' in text:
        start = text.find('```') + 3
        end = text.find('```', start)
        text = text[start:end].strip()

    return json.loads(text)
```

## Error Handling

```python
def safe_gemini_call(func, *args, max_retries=3):
    """Retry logic for API calls"""
    for attempt in range(max_retries):
        try:
            return func(*args)
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Gemini API failed after {max_retries} attempts: {e}")
                return None
            time.sleep(2 ** attempt)  # Exponential backoff
```

## Optimization Tips

1. **Minimize API calls** - Only capture essential screenshots
2. **Batch requests** - Send multiple images in one call when comparing
3. **Cache responses** - Save Gemini responses to avoid re-analysis
4. **Use appropriate model** - `gemini-2.0-flash-exp` for speed, `gemini-2.5-flash` for accuracy
5. **Compress images** - Reduce PNG size before sending (max 4MB per image)

## Cost Considerations

- Gemini 2.0 Flash: ~$0.075 per 1M input tokens (images count as tokens)
- Typical screenshot: ~1000-2000 tokens
- Full workflow: ~5-10 screenshots = $0.001-0.002 per website

## Integration with SKILL.md

The workflow now becomes fully automated:

**Before:** Manual pause → copy screenshot → paste to Gemini → copy response → continue

**After:** Automatic capture → API call → parse response → continue

No user intervention required unless API fails or results are unclear.
