# Gemini Vision API Integration

Automated screenshot analysis using Google Gemini API for website replication.

## Overview

This integration provides automated screenshot analysis to eliminate manual copy-paste workflows. The `gemini_analyzer.py` script directly sends image data to Gemini and parses structured responses.

## Prerequisites

- Google Gemini API key (set as environment variable: `GEMINI_API_KEY`)
- Chrome DevTools MCP for screenshot capture
- Python 3.x with `google-genai` package

## Installation

```bash
pip install google-genai
export GEMINI_API_KEY="your-api-key-here"
```

## Usage

The analyzer provides 5 analysis functions via CLI:

```bash
# 1. Initial overview analysis
python scripts/gemini_analyzer.py overview <image_path>

# 2. Compare scroll positions for animation detection
python scripts/gemini_analyzer.py compare <image1> <image2> [image3...]

# 3. Extract component hierarchy
python scripts/gemini_analyzer.py components <image_path> [section_name]

# 4. Extract design tokens
python scripts/gemini_analyzer.py tokens <image_path>

# 5. Verify output vs original
python scripts/gemini_analyzer.py verify <original> <generated>
```

## Analysis Functions

### 1. Overview Analysis

**Purpose:** Initial page understanding - layout structure, likely animated elements, design patterns

**Input:** Full-page screenshot

**Output:** JSON with:
- Layout sections and patterns
- Likely animated elements with descriptions
- Design system overview (colors, typography, spacing)
- Notable elements (custom graphics, interactive components)

**Usage in workflow:** Phase 1 - Initial Load

### 2. Scroll Position Comparison

**Purpose:** Animation detection by comparing visual changes

**Input:** Multiple screenshots at different scroll positions

**Output:** JSON with:
- Changed elements with descriptions
- Animation types (fade, slide, scale, parallax)
- Start and end states
- Element positions and content

**Usage in workflow:** Phase 2 - DOM Reconnaissance

### 3. Component Extraction

**Purpose:** Generate component hierarchy for code generation

**Input:** Screenshot of specific section

**Output:** JSON with:
- Component tree structure
- Layout methods (flex, grid, absolute)
- Styling details
- Responsive considerations

**Usage in workflow:** Phase 6 - Code Generation

### 4. Design Token Extraction

**Purpose:** Extract design system tokens

**Input:** Full-page screenshot

**Output:** JSON with:
- Color palette (primary, secondary, accent, backgrounds, text)
- Typography (families, weights, scale)
- Spacing system
- Effects (border radius, shadows, gradients)

**Usage in workflow:** Phase 4 - CSS Extraction

### 5. Output Verification

**Purpose:** Compare original vs generated output

**Input:** Two screenshots (original and recreated)

**Output:** JSON with:
- Matching elements
- Differences (layout, spacing, colors, typography)
- Missing or extra elements
- Priority fixes with severity

**Usage in workflow:** Phase 6 - Post-generation verification

## Workflow Integration

### Phase 1: Initial Overview (Automated)

```bash
# 1. Capture full-page screenshot
take_screenshot(fullPage: true) → capture/overview.png

# 2. Analyze with Gemini
python scripts/gemini_analyzer.py overview capture/overview.png > data/gemini-overview.json

# 3. Parse response and build initial watch list
```

### Phase 2: Animation Detection (Automated)

```bash
# 1. Capture strategic scroll positions
take_screenshot at scroll 0 → capture/scroll-0.png
take_screenshot at scroll 800 → capture/scroll-800.png
take_screenshot at scroll pageHeight/2 → capture/scroll-mid.png

# 2. Compare positions
python scripts/gemini_analyzer.py compare capture/scroll-*.png > data/animation-detection.json

# 3. Refine watch list based on visual changes
```

### Phase 4: Style Extraction (Automated)

```bash
# 1. Extract design tokens from overview
python scripts/gemini_analyzer.py tokens capture/overview.png > data/design-tokens.json

# 2. Generate CSS custom properties
```

### Phase 6: Verification (Optional)

```bash
# 1. Capture generated output
take_screenshot of generated version → capture/generated.png

# 2. Compare with original
python scripts/gemini_analyzer.py verify capture/overview.png capture/generated.png > data/verification.json

# 3. Apply priority fixes
```

## Optimization Tips

1. **Minimize API calls** - Only capture essential screenshots
2. **Batch requests** - Send multiple images in one call when comparing
3. **Cache responses** - Save Gemini responses to avoid re-analysis
4. **Use appropriate model** - `gemini-2.0-flash-exp` for speed
5. **Compress images** - Reduce PNG size before sending (max 4MB per image)

## Cost Considerations

- Gemini 2.0 Flash: ~$0.075 per 1M input tokens
- Typical screenshot: ~1000-2000 tokens
- Full workflow: ~5-10 screenshots = $0.001-0.002 per website

## Error Handling

The analyzer includes automatic retry logic with exponential backoff:
- 3 retry attempts for failed API calls
- Graceful JSON parsing with fallback to raw text
- Clear error messages for debugging
