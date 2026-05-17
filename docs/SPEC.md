# Pulse - Landing Page Specification

## Project Overview
- **Project Name**: Pulse Landing Page
- **Type**: Single-page marketing website
- **Core Functionality**: Marketing landing page for Pulse API - a stock market and Mutual Funds data provider from Yahoo Finance
- **Target Users**: Developers, fintech startups, individual investors, hobbyists

## UI/UX Specification

### Layout Structure
- **Header**: Fixed navigation with logo and nav links
- **Hero Section**: Main headline, tagline, CTA buttons, code snippet preview
- **Features Section**: 3-column grid of key features
- **Pricing Section**: Free vs Self-hosted comparison
- **Demo Section**: Live API example with mock response
- **Footer**: Links, copyright, social

### Responsive Breakpoints
- Mobile: < 768px (single column, stacked)
- Tablet: 768px - 1024px (2 columns where applicable)
- Desktop: > 1024px (full layout)

### Visual Design

#### Color Palette
- **Background Primary**: `#0a0a0f` (near black)
- **Background Secondary**: `#12121a` (dark navy)
- **Background Card**: `#1a1a24` (elevated surface)
- **Text Primary**: `#f0f0f5` (off-white)
- **Text Secondary**: `#8888a0` (muted)
- **Accent Primary**: `#00d4aa` (vibrant teal/green - money/crypto feel)
- **Accent Secondary**: `#ff6b35` (warm orange for contrast)
- **Border**: `#2a2a3a` (subtle borders)
- **Code Background**: `#0d0d12`

#### Typography
- **Headings**: "Outfit" (Google Fonts) - modern geometric sans
- **Body**: "DM Sans" (Google Fonts) - clean readable
- **Code**: "JetBrains Mono" (Google Fonts) - monospace for data feel

#### Font Sizes
- Hero Title: 56px (desktop), 36px (mobile)
- Section Title: 40px (desktop), 28px (mobile)
- Body: 16px
- Small: 14px

#### Spacing System
- Section padding: 100px vertical (desktop), 60px (mobile)
- Container max-width: 1200px
- Card padding: 32px
- Element gap: 24px

#### Visual Effects
- Subtle grid pattern overlay on hero background
- Glow effect on accent elements
- Cards have subtle border glow on hover
- Smooth fade-in animations on scroll
- Code block syntax highlighting

### Components

#### Navigation
- Logo (Pulse text with pulse animation dot)
- Links: Features, Pricing, Demo, GitHub
- CTA button: "Get API Key"

#### Hero Section
- Main headline: "Get Stock Market Data in Seconds"
- Subheadline: "Pulse provides simple REST APIs for real-time stock quotes, historical data, and Mutual Funds from Yahoo Finance"
- Two CTAs: "Start Free" (primary), "View Docs" (secondary)
- Code preview showing API call and response

#### Features Grid
1. **Real-time Quotes** - Current stock prices with 15-min delay
2. **Historical Data** - OHLCV data with customizable ranges
3. **Mutual Funds** - NAV and performance data for funds
4. **Simple API** - RESTful endpoints, JSON responses
5. **Self-Hostable** - Run your own instance
6. **Free Tier** - Limited demo access

#### Pricing Cards
- **Free Tier**: Limited requests, demo endpoints, community support
- **Self-Hosted**: Unlimited requests, own infrastructure, full control

#### Demo Section
- Interactive example showing API call
- Display formatted JSON response
- "Copy" button for curl command

#### Footer
- GitHub link
- Simple copyright

## Functionality Specification

### Core Features
- Smooth scroll navigation
- Scroll-triggered fade-in animations
- Copy to clipboard for code snippets
- Hover effects on interactive elements

### User Interactions
- Click nav links → smooth scroll to section
- Hover cards → subtle glow effect
- Click "Copy" → copy curl command to clipboard with feedback
- Click CTA → visual feedback (can link to #)

### Animations
- Hero content fades in on load (staggered)
- Sections fade in on scroll
- Cards have hover lift effect
- Subtle pulse animation on logo

## Acceptance Criteria
- [x] Page loads with dark theme
- [x] Navigation is fixed and functional
- [x] Hero section displays with code preview
- [x] All 6 features are visible
- [x] Pricing section shows both tiers
- [x] Demo section shows mock API response
- [x] Footer with links is present
- [x] Responsive on mobile/tablet/desktop
- [x] Animations work smoothly
- [x] Copy button copies code to clipboard