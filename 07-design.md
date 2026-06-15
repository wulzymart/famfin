# Design System: FamFin — Family Finance Manager

## Purpose
This document defines the visual design system, component library, and UI patterns
for FamFin. All frontend work MUST conform to this design system. Every frontend
task must reference this document.

## Design Principles
- **Clarity**: Financial data must be instantly readable. No ambiguity in numbers.
- **Trust**: Clean, professional appearance that inspires confidence in financial data.
- **Efficiency**: Common actions (add expense, check budget) within 2 clicks/taps.
- **Calm**: Finance can be stressful. The UI should feel calm, not alarming.
- **Privacy**: Visual cues that data is local and secure (lock icons, "local-only" badge).

## Typography
| Role | Font Family | Weight | Size | Line Height |
|------|------------|--------|------|-------------|
| Heading 1 | Inter | 700 (Bold) | 24px (1.5rem) | 1.3 |
| Heading 2 | Inter | 600 (SemiBold) | 20px (1.25rem) | 1.3 |
| Heading 3 | Inter | 600 (SemiBold) | 16px (1rem) | 1.4 |
| Body | Inter | 400 (Regular) | 14px (0.875rem) | 1.5 |
| Body Small | Inter | 400 (Regular) | 12px (0.75rem) | 1.5 |
| Caption | Inter | 400 (Regular) | 11px (0.6875rem) | 1.4 |
| Mono (amounts) | JetBrains Mono | 500 (Medium) | 14px (0.875rem) | 1.5 |

## Color Palette
| Token | Value | Usage |
|-------|-------|-------|
| color-primary | #2563EB | Primary actions, links, active states |
| color-primary-hover | #1D4ED8 | Primary hover state |
| color-primary-light | #DBEAFE | Primary background tint |
| color-secondary | #64748B | Secondary text, icons |
| color-success | #16A34A | Income, positive values, success states |
| color-success-light | #DCFCE7 | Success background |
| color-warning | #F59E0B | Warnings, budget at 80% |
| color-warning-light | #FEF3C7 | Warning background |
| color-error | #DC2626 | Expenses, negative values, errors, over budget |
| color-error-light | #FEE2E2 | Error background |
| color-background | #F8FAFC | Page background |
| color-surface | #FFFFFF | Cards, panels, modals |
| color-surface-hover | #F1F5F9 | Hover state for cards |
| color-text-primary | #0F172A | Main text |
| color-text-secondary | #475569 | Subtitles, hints, labels |
| color-text-muted | #94A3B8 | Placeholders, disabled text |
| color-border | #E2E8F0 | Borders, dividers |
| color-border-focus | #2563EB | Focus ring color |

## Spacing Scale
| Token | Value | Usage |
|-------|-------|-------|
| space-xs | 4px | Tight spacing between related elements |
| space-sm | 8px | Icon-to-text spacing |
| space-md | 16px | Default spacing within components |
| space-lg | 24px | Between sections |
| space-xl | 32px | Between major sections |
| space-2xl | 48px | Page-level spacing |

## Breakpoints
| Name | Min Width | Target |
|------|-----------|--------|
| mobile | 0px | Phones (primary Telegram, dashboard secondary) |
| tablet | 768px | Tablets, small laptops |
| desktop | 1024px | Laptops, desktops |
| wide | 1440px | Large monitors |

## Border Radius
| Token | Value | Usage |
|-------|-------|-------|
| radius-sm | 4px | Tags, badges, small buttons |
| radius-md | 8px | Cards, inputs, buttons |
| radius-lg | 12px | Modals, large cards |
| radius-full | 9999px | Avatars, circular buttons |

## Shadows
| Token | Value | Usage |
|-------|-------|-------|
| shadow-sm | 0 1px 2px rgba(0,0,0,0.05) | Cards at rest |
| shadow-md | 0 4px 6px rgba(0,0,0,0.07) | Cards hover, dropdowns |
| shadow-lg | 0 10px 15px rgba(0,0,0,0.1) | Modals |

## Component Library

### SummaryCard
- **Purpose**: Display a single metric (income, expense, savings)
- **Variants**: income (green), expense (red), savings (blue), neutral (gray)
- **States**: default, loading (skeleton), error
- **Props**: title, amount, icon, trend (up/down/flat), period

### SpendingChart
- **Purpose**: Line/bar chart of spending over time
- **Variants**: line (trends), bar (daily), area (cumulative)
- **States**: default, loading, empty (no data)
- **Props**: data[], period, currency

### CategoryBreakdown
- **Purpose**: Pie/donut chart of spending by category
- **Variants**: pie, donut, bar (horizontal)
- **States**: default, loading, empty
- **Props**: data[], total, onCategoryClick

### TransactionList
- **Purpose**: Paginated list of transactions
- **States**: default, loading, empty, error
- **Props**: transactions[], onEdit, onDelete, onFilter
- **Accessibility**: Keyboard navigation, screen reader announcements

### TransactionForm
- **Purpose**: Add/edit transaction
- **States**: create, edit, submitting, error
- **Fields**: amount (NGN), date, category (select), description, type (income/expense)

### ReceiptGallery
- **Purpose**: Grid of receipt thumbnails
- **States**: default, loading, empty
- **Props**: receipts[], onSelect, onDelete

### ReceiptDetail
- **Purpose**: Full receipt view with extracted items
- **States**: viewing, editing (correcting OCR), processing
- **Props**: receipt, items[], onSave, onReprocess

### GroceryList
- **Purpose**: Interactive grocery shopping list
- **States**: default, adding-item, checking-out
- **Props**: list, items[], onAddItem, onCheckItem, onDeleteItem

### PriceTracker
- **Purpose**: Price history chart for a grocery item
- **States**: default, loading, empty
- **Props**: itemName, priceHistory[], stores[]

### BudgetProgress
- **Purpose**: Progress bar showing budget vs actual
- **Variants**: safe (<80%), warning (80-100%), danger (>100%)
- **Props**: budget, spent, category, period

### SavingsWidget
- **Purpose**: AI-generated savings suggestions
- **States**: default, loading, empty
- **Props**: suggestions[]

### DateRangePicker
- **Purpose**: Select date range for dashboard views
- **Variants**: daily, weekly, monthly, yearly, custom
- **Props**: value, onChange, minDate, maxDate

### Button
- **Purpose**: Action trigger
- **Variants**: primary, secondary, danger, ghost
- **Sizes**: sm, md, lg
- **States**: default, hover, active, disabled, loading

### Input
- **Purpose**: Text input field
- **Variants**: text, number, date, search
- **States**: default, focus, error, disabled
- **Props**: label, placeholder, value, onChange, error

### Select
- **Purpose**: Dropdown selection
- **States**: default, open, focus, error, disabled
- **Props**: label, options[], value, onChange

### Modal
- **Purpose**: Overlay dialog
- **States**: open, closing
- **Props**: title, children, onClose, onConfirm

## Layout Grid
- Max content width: 1200px
- Dashboard: 12-column grid, cards span 3-6 columns depending on breakpoint
- Sidebar navigation on desktop (240px), bottom nav on mobile
- Main content area: fluid width within max-width

## Iconography
- Icon set: Lucide React (consistent, clean, tree-shakeable)
- Icon size: 16px (inline), 20px (buttons), 24px (navigation)
- Icons MUST have aria-labels or aria-hidden
- Category icons: emoji (from categories table) for quick visual recognition

## Motion / Animation
- Transition duration: 150ms (micro), 300ms (macro)
- Easing: ease-out for enter, ease-in for exit
- Skeleton loaders for data fetching (no spinners for < 1s loads)
- Respect prefers-reduced-motion: reduce all animations

## Accessibility Requirements
- All interactive elements keyboard accessible (Tab, Enter, Space, Escape)
- Focus indicators visible (2px solid color-primary outline)
- Color not the sole means of conveying information (icons + text)
- ARIA labels for icon-only buttons
- Form inputs associated with labels (htmlFor)
- Error messages announced to screen readers (aria-live="polite")
- Minimum touch target: 44x44px on mobile
- Skip navigation link for keyboard users

## Responsive Behavior
- Mobile: Single column, bottom navigation, cards stack vertically
- Tablet: 2-column grid, sidebar collapses to icons
- Desktop: Full 12-column grid, expanded sidebar
- Charts: Simplify on mobile (fewer data points, larger touch targets)

## Dark Mode
- Supported via Tailwind dark mode (class-based)
- Dark background: #0F172A, surface: #1E293B
- All colors have dark mode variants
- Toggle in header, preference saved to localStorage

## Usage Guidelines
- ALWAYS use design tokens (Tailwind classes), never hardcode colors or spacing
- ALWAYS use components from the component library, never duplicate styling
- ALWAYS use JetBrains Mono for monetary amounts
- ALWAYS format NGN amounts with ₦ symbol and comma separators (₦5,000.00)
- ALWAYS test with keyboard navigation
- ALWAYS test with screen reader
- NEVER use inline styles unless dynamic (e.g., calculated chart positions)
- NEVER use more than 3 font sizes in a single component
- NEVER show raw numbers without context (always show currency, date, category)
