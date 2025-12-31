# Gemini Screenshot Analysis Template

Copy this prompt along with the screenshot(s) to Gemini.

---

## Template 1: Initial Overview

**Use when:** First loading the page, understanding structure

```
Analyze this website screenshot and identify:

1. LAYOUT STRUCTURE
   - Main sections (header, hero, features, testimonials, footer, etc.)
   - Layout pattern (single column, grid, sidebar, etc.)
   - Approximate breakpoint behavior

2. LIKELY ANIMATED ELEMENTS
   Look for elements that typically animate on scroll:
   - Hero text/images (often fade in or slide up)
   - Cards or feature items (often staggered reveal)
   - Statistics or counters
   - Background elements (parallax candidates)
   - CTAs or buttons

3. DESIGN PATTERNS
   - Primary colors
   - Typography style (serif, sans-serif, decorative)
   - Spacing patterns (tight, spacious)
   - Visual style (minimal, bold, gradient-heavy, etc.)

4. NOTABLE ELEMENTS
   - Any custom illustrations or graphics
   - Video embeds
   - Interactive elements (sliders, tabs, accordions)
   - Fixed/sticky elements (navigation, CTAs)

Output as structured list I can use programmatically.
```

---

## Template 2: Animation Detection (Scroll Comparison)

**Use when:** Comparing screenshots at different scroll positions

```
I'm showing you screenshots of the same page at different scroll positions.

Compare them and identify:

1. ELEMENTS THAT CHANGED
   - What elements appear/disappear?
   - What elements moved position?
   - What elements changed opacity?
   - What elements changed size/scale?

2. ANIMATION TYPE
   For each changed element, describe:
   - Starting state (in earlier screenshot)
   - Ending state (in later screenshot)
   - Likely animation type (fade, slide, scale, reveal, parallax)

3. ELEMENT IDENTIFICATION
   Describe each animated element by:
   - Visual description ("the large heading in the hero")
   - Approximate position ("top third of page, left aligned")
   - Content if readable ("Get Started Today" button)

Output as structured list with clear element descriptions.
```

---

## Template 3: Component Breakdown

**Use when:** Ready to generate code, need component structure

```
Analyze this website section and break it down into components:

1. COMPONENT HIERARCHY
   - Parent container
   - Child components
   - Repeated patterns (cards, list items)

2. FOR EACH COMPONENT
   - Semantic HTML element (section, article, div, etc.)
   - Layout method (flex, grid, absolute)
   - Key styles (colors, spacing, borders, shadows)
   - Content types (text, image, icon, button)

3. RESPONSIVE CONSIDERATIONS
   - What likely stacks on mobile?
   - What likely hides on mobile?
   - What likely changes size?

Output as pseudo-code component tree:

Container (flex, column, gap-8)
├── Heading (h2, text-4xl, font-bold)
├── Subheading (p, text-gray-600)
└── CardGrid (grid, 3-col)
    └── Card (repeated) (rounded, shadow, padding-6)
        ├── Icon (48px, primary-color)
        ├── Title (h3, text-xl)
        └── Description (p, text-sm)
```

---

## Template 4: Style Extraction

**Use when:** Need exact design tokens

```
Extract the design system from this screenshot:

1. COLORS
   - Primary color (main brand color)
   - Secondary color
   - Accent color
   - Background colors
   - Text colors (headings, body, muted)
   
   Provide as hex codes if possible, or closest approximation.

2. TYPOGRAPHY
   - Heading font (serif/sans-serif, weight)
   - Body font
   - Size scale (approximate: small, base, large, xl, 2xl, etc.)

3. SPACING
   - Section padding
   - Component gaps
   - Element margins

4. EFFECTS
   - Border radius scale
   - Shadow styles
   - Gradient usage

Output as Tailwind-style tokens or CSS custom properties.
```

---

## Template 5: Verification

**Use when:** Comparing original vs generated output

```
I'm showing you two screenshots:
1. Original website
2. My recreated version

Compare them and identify:

1. MATCHES WELL
   - What looks correct/identical?

2. DIFFERENCES
   - Layout differences
   - Spacing differences
   - Color differences
   - Typography differences
   - Missing elements
   - Extra elements

3. PRIORITY FIXES
   - What's the most visually obvious difference to fix first?

Be specific about locations and elements.
```

---

## Usage Notes

- Always provide context about what you're trying to achieve
- If sending multiple screenshots, label them clearly (scroll-0, scroll-500, etc.)
- Ask for structured output you can parse
- Follow up with specific questions if initial analysis is too vague
