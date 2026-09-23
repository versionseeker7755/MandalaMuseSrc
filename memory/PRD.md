# MandalaMuse - Product Requirements Document

## Original Problem Statement
Build a micro-SaaS called **MandalaMuse**: an AI-powered "Sacred Geometry Studio" that generates ritual-ready generative art—mandalas, yantras, sigils, and geometric grids—based on a user's intention, preferred tradition/style, and constraints. Outputs include main artwork, social crops, printable poster layout, and meaning card with symbolism and ritual prompts.

## Target Audience
- Spiritual creators and modern mystics
- Wellness coaches, yoga/meditation teachers
- Sound healers, tarot/oracle creators
- Etsy sellers of spiritual prints
- Festival vendors, holistic brands
- Content creators posting "intention art" on social media

## Core Requirements (Static)
1. **AI-Powered Art Generation**: Transform intentions into sacred geometry using OpenAI GPT Image
2. **Procedural Vector Generation**: Mathematically precise SVG using φ ratio
3. **Multiple Style Traditions**: Vedic, Hermetic, Minimalist, Art Nouveau, Sci-Fi Mystic
4. **Geometry Frameworks**: Seed of Life, Flower of Life, Golden Ratio, Metatron's Cube, Sigil Core
5. **Customization**: Symmetry types (4/6/8/12-fold), color palettes
6. **Output Sets**: Main artwork, meaning card with ritual prompts
7. **Export Formats**: High-res PNG, SVG, PDF poster layouts
8. **User System**: JWT auth + Google OAuth social login
9. **Credits System**: Stripe payments for credit packages
10. **Energy Presets**: Save and reuse configurations
11. **Admin Portal**: Full admin dashboard for user and content management

## What's Been Implemented

### Completed Features (March 2026)
- Full geometry engine with 11 frameworks (Seed of Life, Flower of Life, Golden Spiral, etc.)
- φ-based Stroke Hierarchy v3.3
- Output Profile System (Sigil/Blueprint modes)
- Hermetic Quadrant Mirror
- Admin Portal with user/artwork/bug management
- Stripe Live Mode payments with credit packages
- JWT + Google OAuth authentication
- Credit Audit Log
- Stroke Styling Options (linecap/linejoin)
- Terms of Use modal
- Refund Policy on Credits page
- Bug Report floating button

### Bug Fixes (March 2026)
- Registration duplicate email error: Fixed "Failed to execute 'clone' on 'Response'" error
- Admin test account filtering: Extended to filter @test, @example, @mandalamuse.com domains + automated prefixes
- Admin dashboard stats: Now shows real user count (excludes test accounts)
- Bug report button: Repositioned to avoid Emergent badge overlap

## Prioritized Backlog

### P0 - Critical
- [ ] Refactor geometry_engine.py (4500+ lines → modular package)

### P1 - High Priority
- [ ] Admin Mass Emailing UI (Resend integration)
- [ ] Path Joining / Boolean Union for overlapping vector paths
- [ ] Social media crop variations

### P2 - Medium Priority
- [ ] Energy Presets enhancements
- [ ] Series generation (multiple variations per intention)
- [ ] SVG Export for AI-generated art
- [ ] Custom color picker
- [ ] Artwork sharing (public links)
- [ ] Subscription plans

### P3 - Nice to Have
- [ ] AI-generated affirmations
- [ ] Community gallery
- [ ] API access for integrations

## Technical Architecture
```
Frontend (React 19 + Tailwind + Shadcn/UI)
├── Landing, Auth, Dashboard, Studio, Credits, Presets
├── Admin Portal (Dashboard, Users, Artworks, Bugs, Transactions, Emails)
└── Components: BugReportButton, TermsOfUseModal, CreditHistory, LazyThumbnail

Backend (FastAPI + MongoDB)
├── server.py (main routes)
├── admin_routes.py (admin panel)
├── geometry_engine.py (4500+ lines - needs refactoring)
└── geometry_engine/ (abandoned refactor attempt)

Integrations: Stripe (Live), Resend, OpenAI GPT Image (Emergent LLM Key)
```

## Environment Variables
- MONGO_URL, DB_NAME
- EMERGENT_LLM_KEY (for OpenAI GPT Image)
- STRIPE_API_KEY
- JWT_SECRET

## Known Issues (External/Config)
- Google Pay: Device/Stripe Dashboard config issue
- Admin Emails: Domain MX records needed for mandalamuse.com
