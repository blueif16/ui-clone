#!/usr/bin/env python3
"""
Gemini Vision API Integration for Website Replication
Automated screenshot analysis without manual intervention
"""

import os
import json
import time
import base64
from pathlib import Path
from typing import Dict, List, Optional, Union

from dotenv import load_dotenv

# Load variables from .env into os.environ
load_dotenv() 

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Error: google-genai package not installed")
    print("Install with: pip install google-genai")
    exit(1)


class GeminiAnalyzer:
    """Automated screenshot analysis using Gemini Vision API"""

    def __init__(self, api_key: Optional[str] = None, model: str = 'gemini-3-pro-preview'):
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment")

        self.model = model
        self.client = genai.Client(api_key=self.api_key)
        self.cache_dir = Path('.gemini-cache')
        self.cache_dir.mkdir(exist_ok=True)

    def _load_image(self, image_path: Union[str, Path]) -> bytes:
        """Load image file as bytes"""
        with open(image_path, 'rb') as f:
            return f.read()

    def _call_gemini(self, image_data: bytes, prompt: str, max_retries: int = 3) -> str:
        """Make API call with retry logic"""
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=[
                        types.Part.from_bytes(
                            data=image_data,
                            mime_type='image/png'
                        ),
                        prompt
                    ]
                )
                return response.text
            except Exception as e:
                if attempt == max_retries - 1:
                    raise Exception(f"Gemini API failed after {max_retries} attempts: {e}")
                time.sleep(2 ** attempt)  # Exponential backoff

    def _parse_json_response(self, text: str) -> Dict:
        """Extract JSON from Gemini response (handles markdown wrapping)"""
        # Remove markdown code blocks if present
        if '```json' in text:
            start = text.find('```json') + 7
            end = text.find('```', start)
            text = text[start:end].strip()
        elif '```' in text:
            start = text.find('```') + 3
            end = text.find('```', start)
            text = text[start:end].strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            # Fallback: return raw text if not valid JSON
            return {"raw_response": text, "parse_error": str(e)}

    def analyze_overview(self, image_path: Union[str, Path]) -> Dict:
        """
        Template 1: Initial Overview Analysis
        Identifies layout structure, likely animated elements, design patterns
        """
        prompt = """Analyze this website screenshot and provide a JSON response with:

{
  "layout": {
    "sections": ["header", "hero", "features", "testimonials", "footer"],
    "pattern": "single-column | grid | sidebar",
    "breakpoints": ["mobile-first", "desktop-first"]
  },
  "animated_elements": [
    {
      "type": "hero-text | card | statistic | background | cta",
      "description": "visual description",
      "location": "top | middle | bottom",
      "likely_animation": "fade-in | slide-up | scale | parallax"
    }
  ],
  "design": {
    "colors": ["#hex1", "#hex2"],
    "typography": "serif | sans-serif | decorative",
    "spacing": "tight | normal | spacious",
    "style": "minimal | bold | gradient-heavy"
  },
  "notable": {
    "custom_graphics": true/false,
    "video_embeds": true/false,
    "interactive": ["slider", "tabs", "accordion"],
    "fixed_elements": ["navigation", "cta"]
  }
}

Be specific and provide actionable data."""

        image_data = self._load_image(image_path)
        response = self._call_gemini(image_data, prompt)
        return self._parse_json_response(response)

    def compare_scroll_positions(self, image_paths: List[Union[str, Path]]) -> Dict:
        """
        Template 2: Animation Detection via Scroll Comparison
        Compares multiple screenshots at different scroll positions
        """
        prompt = f"""I'm showing you {len(image_paths)} screenshots of the same page at different scroll positions.

Compare them and provide JSON response:

{{
  "changed_elements": [
    {{
      "description": "visual description of element",
      "position": "top-third | middle | bottom-third",
      "content": "readable text if any",
      "changes": {{
        "appeared": true/false,
        "moved": true/false,
        "opacity_changed": true/false,
        "size_changed": true/false
      }},
      "animation_type": "fade | slide | scale | reveal | parallax",
      "start_state": "description",
      "end_state": "description"
    }}
  ]
}}

Be specific about what changed between scroll positions."""

        # Load all images
        images_data = [self._load_image(path) for path in image_paths]

        # For multiple images, send them all in one request
        contents = []
        for i, img_data in enumerate(images_data):
            contents.append(types.Part.from_bytes(data=img_data, mime_type='image/png'))
        contents.append(prompt)

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents
        )

        return self._parse_json_response(response.text)

    def extract_components(self, image_path: Union[str, Path], section_name: str = "main") -> Dict:
        """
        Template 3: Component Breakdown
        Generates component hierarchy for code generation
        """
        prompt = f"""Analyze this website section ({section_name}) and provide JSON component tree:

{{
  "component_tree": [
    {{
      "name": "Container",
      "element": "section | article | div",
      "layout": "flex | grid | absolute",
      "styles": {{
        "display": "flex",
        "direction": "column",
        "gap": "2rem"
      }},
      "children": [
        {{
          "name": "Heading",
          "element": "h2",
          "content_type": "text",
          "styles": {{"fontSize": "2.5rem", "fontWeight": "bold"}}
        }}
      ]
    }}
  ],
  "responsive": {{
    "mobile_stacks": ["CardGrid"],
    "mobile_hides": ["Sidebar"],
    "size_changes": ["Heading"]
  }}
}}

Provide complete hierarchy with styling details."""

        image_data = self._load_image(image_path)
        response = self._call_gemini(image_data, prompt)
        return self._parse_json_response(response)

    def extract_design_tokens(self, image_path: Union[str, Path]) -> Dict:
        """
        Template 4: Style Extraction
        Extracts design system tokens
        """
        prompt = """Extract the design system from this screenshot as JSON:

{
  "colors": {
    "primary": "#hex",
    "secondary": "#hex",
    "accent": "#hex",
    "background": ["#hex1", "#hex2"],
    "text": {
      "heading": "#hex",
      "body": "#hex",
      "muted": "#hex"
    }
  },
  "typography": {
    "heading": {
      "family": "font name",
      "weight": 700,
      "style": "serif | sans-serif"
    },
    "body": {
      "family": "font name",
      "weight": 400
    },
    "scale": {
      "sm": "0.875rem",
      "base": "1rem",
      "lg": "1.125rem",
      "xl": "1.25rem",
      "2xl": "1.5rem"
    }
  },
  "spacing": {
    "section_padding": "4rem",
    "component_gap": "2rem",
    "element_margin": "1rem"
  },
  "effects": {
    "border_radius": ["0.25rem", "0.5rem", "1rem"],
    "shadows": ["0 1px 3px rgba(0,0,0,0.1)"],
    "gradients": ["linear-gradient(...)"]
  }
}

Provide hex codes and exact measurements where visible."""

        image_data = self._load_image(image_path)
        response = self._call_gemini(image_data, prompt)
        return self._parse_json_response(response)

    def verify_output(self, original_path: Union[str, Path], generated_path: Union[str, Path]) -> Dict:
        """
        Template 5: Verification
        Compares original vs generated output
        """
        prompt = """I'm showing you two screenshots:
1. Original website
2. Recreated version

Compare and provide JSON:

{
  "matches": [
    "what looks correct/identical"
  ],
  "differences": {
    "layout": ["specific differences"],
    "spacing": ["specific differences"],
    "colors": ["specific differences"],
    "typography": ["specific differences"],
    "missing": ["elements not present in recreation"],
    "extra": ["elements added that weren't in original"]
  },
  "priority_fixes": [
    {
      "issue": "description",
      "location": "where in the page",
      "severity": "high | medium | low"
    }
  ]
}

Be specific about locations and elements."""

        original_data = self._load_image(original_path)
        generated_data = self._load_image(generated_path)

        contents = [
            types.Part.from_bytes(data=original_data, mime_type='image/png'),
            types.Part.from_bytes(data=generated_data, mime_type='image/png'),
            prompt
        ]

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents
        )

        return self._parse_json_response(response.text)


def main():
    """CLI interface for testing"""
    import sys

    if len(sys.argv) < 3:
        print("Usage:")
        print("  python gemini_analyzer.py overview <image_path>")
        print("  python gemini_analyzer.py compare <image1> <image2> [image3...]")
        print("  python gemini_analyzer.py components <image_path> [section_name]")
        print("  python gemini_analyzer.py tokens <image_path>")
        print("  python gemini_analyzer.py verify <original> <generated>")
        sys.exit(1)

    command = sys.argv[1]
    analyzer = GeminiAnalyzer()

    try:
        if command == "overview":
            result = analyzer.analyze_overview(sys.argv[2])
        elif command == "compare":
            result = analyzer.compare_scroll_positions(sys.argv[2:])
        elif command == "components":
            section = sys.argv[3] if len(sys.argv) > 3 else "main"
            result = analyzer.extract_components(sys.argv[2], section)
        elif command == "tokens":
            result = analyzer.extract_design_tokens(sys.argv[2])
        elif command == "verify":
            result = analyzer.verify_output(sys.argv[2], sys.argv[3])
        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

        print(json.dumps(result, indent=2))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

