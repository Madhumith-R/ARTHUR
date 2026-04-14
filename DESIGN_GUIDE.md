# Design Guide - Minimalist UI/UX

## Design Philosophy

The Course Automation Platform follows a **minimalist, content-first design** that prioritizes clarity, usability, and orientation over flashy elements.

## Core Principles

### 1. **Typography**
- **System Fonts**: Uses native system font stack for optimal readability
  - `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif`
- **Font Weights**: Only 500 (medium) and 600 (semibold) for clear hierarchy
- **Letter Spacing**: -0.025em for headings to improve readability
- **Line Height**: 1.6 for body text, 1.2 for headings

### 2. **Color Palette**
```css
--primary: #2563eb          /* Blue - primary actions */
--primary-dark: #1e40af     /* Darker blue - hover states */
--text-primary: #1f2937     /* Near-black - main content */
--text-secondary: #6b7280   /* Gray - secondary content */
--border: #e5e7eb           /* Light gray - borders */
--bg-primary: #ffffff       /* White - cards/panels */
--bg-secondary: #f9fafb     /* Off-white - page background */
```

**Strategy**: Minimal color usage with neutral grays and a single accent color (blue) for focus.

### 3. **Spacing System**
- Based on **0.5rem (8px) units**
- Common values: 0.5rem, 0.75rem, 1rem, 1.25rem, 1.5rem, 2rem, 3rem
- Consistent rhythm creates visual harmony

### 4. **Components**

#### Buttons
- **Primary**: Blue background, white text (high contrast)
- **Secondary**: White background, gray border, subtle hover
- **Icons**: SVG icons (20x20px) aligned with text
- **States**: Subtle color transitions (0.15s ease)

#### Cards
- **Border**: 1px solid border (no heavy shadows)
- **Radius**: 8px for modern, friendly feel
- **Padding**: 1.5rem for comfortable spacing
- **Background**: White on light gray page

#### Forms (Course Wizard)
- **Material Design**: Uses Angular Material for consistency
- **Stepper**: Clear visual progress indicator
- **Validation**: Inline, contextual feedback
- **Layout**: 2-column grid for efficient space use

### 5. **Layout**

#### Dashboard
1. **Header Section**: Large title + subtitle for immediate context
2. **Quick Actions**: Primary CTAs above the fold
3. **Stats Grid**: Key metrics at a glance (4 cards)
4. **Features Grid**: Platform capabilities (4 cards)
5. **System Status**: Technical health information

#### Responsive Grid
- `grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))`
- Automatically adjusts to screen size
- Gap: 1rem for clean separation

### 6. **Visual Hierarchy**

```
Level 1: Page Title (2rem, weight 600)
Level 2: Section Headings (1.25rem, weight 600)
Level 3: Card Titles (1rem, weight 600)
Level 4: Body Text (0.875-1rem, weight 400-500)
```

### 7. **Interactive Elements**

#### Hover States
- **Color Change**: Primary text → Blue
- **Background**: Transparent → Light gray
- **No Transform**: Removed bouncy animations
- **Transition**: 0.2s ease for smooth feel

#### Focus States
- **Outline**: 2px solid blue, 2px offset
- **Accessibility**: Keyboard navigation clearly visible

### 8. **Icons**
- **SVG over emojis**: Professional, consistent rendering
- **Stroke-based**: Heroicons style (24x24px for features, 20x20px for buttons)
- **Color**: Inherits from parent for easy theming

## No-Nos (Removed Elements)

❌ **Gradients**: Removed purple/blue gradients  
❌ **Box Shadows**: Replaced heavy shadows with subtle borders  
❌ **Emojis**: Replaced with SVG icons for professionalism  
❌ **Animations**: Removed bouncy hover effects  
❌ **Multiple Accent Colors**: Single blue instead of purple/blue mix  

## Component Examples

### Dashboard Header
```html
<header class="dashboard-header">
  <h1>Course Automation Platform</h1>
  <p>AI-powered instructional design for modern educators</p>
</header>
```

**Why**: Clear, direct communication without decoration.

### Action Buttons
```html
<button class="action-btn primary">
  <svg><!-- icon --></svg>
  <span>Create Course</span>
</button>
```

**Why**: Icon + text provides both visual and semantic clarity.

### Stat Cards
```html
<div class="stat-card">
  <div class="stat-label">Courses</div>
  <div class="stat-value">0</div>
</div>
```

**Why**: Data-first presentation, no decorative icons needed.

## Accessibility

- ✅ **WCAG AA compliant** contrast ratios
- ✅ **Focus indicators** on all interactive elements
- ✅ **Semantic HTML** (header, nav, main, footer)
- ✅ **Clear hierarchy** with proper heading levels
- ✅ **Descriptive text** (no icon-only buttons)

## Performance

- **Minimal CSS**: ~2KB total (including global styles)
- **No external fonts**: System fonts = 0 network requests
- **SVG icons**: Inline for zero latency
- **No animations**: Reduced repaint/reflow

## Future Enhancements

1. **Dark Mode**: CSS custom properties make theming easy
2. **High Contrast Mode**: Already structured for accessibility
3. **Component Library**: Extract reusable card/button components
4. **Motion Preferences**: Respect `prefers-reduced-motion`

---

**Design Goal**: Every pixel serves a purpose. Every interaction is intentional. The interface gets out of the way and lets instructors focus on creating great courses.
