# MandalaMuse — AI Sacred Geometry Studio

MandalaMuse is an AI-powered micro-SaaS that generates ritual-ready sacred geometry art — mandalas, yantras, sigils, and geometric grids — based on a user's intention, style preferences, and mathematical constraints.

## Features

- **Dual Generation Modes** — AI-powered (OpenAI GPT Image) and procedural vector (custom geometry engine)
- **11 Geometry Frameworks** — Flower of Life, Seed of Life, Metatron's Cube, Golden Spiral, Sri Yantra, Vesica Piscis, Yin Yang, Torus Knot, Nested Mandala, Sigil Core, Sigil Hexagonal
- **φ-Based Stroke Hierarchy** — Mathematically precise line weights derived from the Golden Ratio
- **Output Profiles** — Sigil mode (bold logo-ready silhouettes) and Blueprint mode (technical construction drafts)
- **Hermetic Quadrant Symmetry** — Enforces "As above, so below" mirroring across all four quadrants
- **Multi-Format Export** — PNG, SVG, and PDF poster layouts
- **Credit System** — Stripe-powered payment with tiered credit packages
- **Authentication** — JWT email/password and Google OAuth
- **Admin Portal** — User management, artwork viewer, bug reports, transaction history, email center
- **Meaning Cards** — Auto-generated symbolism breakdowns and ritual prompts for each artwork


### Free credits and email verification

New email/password accounts start with 0 credits and get **10 free credits once they verify their email** (link valid 48 hours; "Resend the email" on the gallery page). Google sign-ins are already verified and get the credits right away. Accounts created before this change are treated as verified. For a demo login, create the account and add credits from Admin → Gift credits; it doesn't need to be verified.

## Tech Stack

| Layer     | Technology                              |
|-----------|-----------------------------------------|
| Frontend  | React, Tailwind CSS, Shadcn/UI, Framer Motion |
| Backend   | FastAPI, Python                         |
| Database  | MongoDB (via Motor async driver)        |
| Payments  | Stripe                                  |
| Email     | Resend                                  |
| AI        | OpenAI GPT Image                        |
| PDF       | ReportLab                               |
| SVG→PNG   | CairoSVG                                |

## Local Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB (local or Atlas)
- Yarn

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend

```bash
cd frontend
yarn install
yarn start
```

## Environment Variables

Create `.env` files in both `backend/` and `frontend/` directories.

### `backend/.env`

```
MONGO_URL=
DB_NAME=
JWT_SECRET=
STRIPE_API_KEY=
STRIPE_WEBHOOK_SECRET=
EMERGENT_LLM_KEY=
RESEND_API_KEY=
ADMIN_EMAIL=
ADMIN_PASSWORD=
```

### `frontend/.env`

```
REACT_APP_BACKEND_URL=
```

## Project Structure

```
backend/
├── server.py            # Main FastAPI app and API routes
├── admin_routes.py      # Admin portal endpoints
├── geometry_engine.py   # Procedural sacred geometry generator
└── requirements.txt

frontend/
├── src/
│   ├── pages/           # Route pages (Studio, Dashboard, Credits, Admin)
│   ├── components/      # Reusable UI components
│   ├── contexts/        # Auth context
│   └── App.jsx          # Root component and routing
└── package.json
```

## License

All rights reserved.
