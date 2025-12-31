# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Claude Code plugin for website replication - capturing and reconstructing website UI and scroll animations through systematic observation. The plugin uses a workflow-driven approach rather than hardcoded scripts.

## Core Philosophy

- **Workflow over code** - The process matters more than hardcoded scripts
- **Observe, don't extract** - Watch what changes, infer the cause
- **Adapt, don't fail** - When standard approaches don't work, try alternatives
- **External vision** - Use Gemini for screenshot analysis when needed
- **Partial success is acceptable** - Capture what you can, note what you couldn't

## Architecture

### Plugin Structure

```
website-replicator/
├── .claude-plugin/
│   └── plugin.json          # Plugin metadata
├── skills/
│   └── website-replicator/
│       └── SKILL.md         # Core workflow logic (300+ lines)
├── templates/
│   └── gemini-analysis.md   # Prompts for Gemini screenshot analysis
├── commands/
│   └── replicate.md         # Entry point command
└── README.md
```

### Key Components

**SKILL.md** - The brain of the operation containing:
- 6-phase workflow (Initial Load → DOM Reconnaissance → Animation Capture → CSS Extraction → Asset Collection → Analysis & Generation)
- Decision trees and fallback strategies
- Tool usage patterns and JavaScript snippets
- Adaptability guidelines for when automation fails

**gemini-analysis.md** - 5 structured templates for Gemini:
1. Initial Overview - Understanding layout and likely animated elements
2. Animation Detection - Comparing scroll position screenshots
3. Component Breakdown - Generating component hierarchy
4. Style Extraction - Extracting design tokens
5. Verification - Comparing original vs generated output

**replicate.md** - Command entry point with options:
- `--quick` - Skip responsive captures
- `--animations-only` - Focus only on scroll animations
- `--static-only` - Skip animation detection

## Usage

### Starting Website Replication

```
/replicate https://example.com
```

The workflow will:
1. Load page and take overview screenshot
2. **AUTOMATED:** Send screenshot to Gemini API for analysis
3. Analyze DOM and build watch list of animated elements
4. Capture scroll animation data
5. Extract styles and assets via Gemini + DOM inspection
6. Generate replication code with optional verification

### Workflow Phases

**Phase 1: Initial Load & Overview**
- Navigate to URL, wait for network idle
- Take full-page screenshot
- **AUTOMATED:** Send to Gemini API for layout/animation analysis
- Capture accessibility tree for structure

**Phase 2: DOM Reconnaissance**
- Try multiple strategies to find animated elements:
  1. Class/attribute heuristics (animate, fade, slide, aos, gsap, etc.)
  2. Transform/opacity detection
  3. Structural analysis (sections, cards, features)
  4. Visual inspection (compare screenshots at different scroll positions)
     - **AUTOMATED:** Gemini API compares images and identifies changes
  5. Manual specification (ask user)

**Phase 3: Animation Capture**
- Inject monitoring script for watched elements
- Slow scroll through page, sampling properties
- Record transform, opacity, position changes at each scroll position
- Fallback to manual sampling if injection fails

**Phase 4: CSS Extraction**
- Extract computed styles for key elements
- **AUTOMATED:** Gemini API extracts design tokens (colors, typography, spacing)
- Capture CSS custom properties (design tokens)
- Test responsive behavior at multiple viewports (375, 768, 1024, 1440)

**Phase 5: Asset Collection**
- List network requests for images, fonts, icons
- Extract inline SVGs
- Note external dependencies (CDN resources)

**Phase 6: Analysis & Generation**
- Analyze animation data to infer triggers and easing
- **AUTOMATED (optional):** Gemini API generates component hierarchy
- Generate code in preferred format (GSAP, CSS scroll-driven, Framer Motion, etc.)
- **AUTOMATED (optional):** Gemini API verifies output vs original

## Dependencies

- **Chrome DevTools MCP** - Required for browser control
- **Google Gemini API** - Automated screenshot analysis (requires API key)
- **Python 3.x** - For Gemini integration helper
- **google-genai package** - Python SDK for Gemini API

### Setup

```bash
# Install Python dependencies
pip install google-genai

# Set API key
export GEMINI_API_KEY="your-api-key-here"
```

### Chrome DevTools MCP Tools Used

```
navigate_page          - Load target URL
wait_for              - Allow page/animations to settle
take_screenshot       - Visual capture for analysis
take_snapshot         - Accessibility tree for structure
evaluate_script       - DOM inspection and monitoring
resize_page           - Responsive testing
list_network_requests - Find CSS/assets
```

## Output Structure

Each replication creates a timestamped directory:

```
./website-replication-{timestamp}/
├── capture/
│   ├── overview.png
│   ├── responsive-{viewport}.png
│   └── scroll-samples/
├── data/
│   ├── dom-structure.json
│   ├── animation-data.json
│   ├── styles.json
│   └── assets.json
├── analysis/
│   └── animation-breakdown.md
└── generated/
    ├── components/
    ├── styles/
    └── animations/
```

## Adaptability Patterns

When standard approaches fail:

| Situation | Action |
|-----------|--------|
| Can't find animated elements | Try structural analysis → visual comparison → ask user |
| Script injection blocked | Use manual sampling approach |
| getComputedStyle returns unexpected | Take screenshot, send to Gemini |
| Scroll doesn't work | Check for scroll hijacking, try different targets |
| Elements not found by selector | Re-analyze DOM, try different selector strategy |
| Page requires interaction | Look for modals/cookies, dismiss them, retry |

## Important Implementation Details

### Element Selector Generation

When capturing elements, generate unique selectors using this priority:
1. ID if available
2. Class combination if unique
3. nth-child as fallback

### Animation Analysis

For each animated element:
1. Find start scroll position (where values first change)
2. Find end scroll position (where values stabilize)
3. Identify changed properties (opacity, translateY, scale, etc.)
4. Infer trigger type (immediate, viewport-based, fixed position)
5. Infer easing by comparing curve to standard easings

### Gemini Integration Points

**AUTOMATED - No manual intervention required:**

Use Gemini for:
- Initial overview understanding (Phase 1)
- Visual comparison between scroll states (Phase 2)
- Design token extraction (Phase 4)
- Component hierarchy generation (Phase 6, optional)
- Output verification (Phase 6, optional)

All Gemini calls are handled automatically via the Python helper:
```bash
python scripts/gemini_analyzer.py <command> <args>
```

See [docs/gemini-integration.md](docs/gemini-integration.md) for implementation details.

**No more manual copy-paste workflow** - Screenshots are captured and analyzed automatically.

## Development Notes

- This is a plugin, not a standalone application - no build/test commands
- All logic is in markdown files (workflow documentation)
- The skill is designed to be read and executed by Claude Code
- Modifications should maintain the workflow-driven, adaptable approach
