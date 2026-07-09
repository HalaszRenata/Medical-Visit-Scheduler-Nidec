# Medical Visit Scheduler

An enterprise-grade medical appointment scheduling system built with modern technologies and Clean Architecture principles.

## Project Overview

Medical Visit Scheduler is a comprehensive platform designed to streamline the management of medical appointments, enabling healthcare providers and patients to efficiently schedule, manage, and attend medical visits.

## Technology Stack

### Frontend
- **React** 18.x - UI library
- **Vite** - Fast build tool and dev server
- **TypeScript** - Type-safe JavaScript
- **Bootstrap 5** - Responsive UI framework

### Backend
- **Python** 3.11+ - Programming language
- **Flask** - Lightweight web framework
- **PostgreSQL** - Relational database

### Authentication & Authorization
- **Azure App Registration** - OAuth 2.0 provider
- **Microsoft Entra ID** - Identity and access management

### External Services
- **Microsoft Graph API** - Email communication

## Architecture

This project follows **Clean Architecture** principles, organizing code into independent layers:

```
Backend Structure:
├── domain/           - Core business entities (independent of frameworks)
├── application/      - Use cases and business logic
├── infrastructure/   - Database, external API integrations
├── presentation/     - API routes and controllers
└── shared/           - Common utilities and helpers

Frontend Structure:
├── domain/           - Business logic and models
├── application/      - State management and services
├── infrastructure/   - API clients and external integrations
├── presentation/     - React components and pages
└── shared/           - Utilities and constants
```

## Project Structure

```
medical-visit-scheduler/
├── backend/              - Flask API application
│   ├── app/
│   │   ├── domain/       - Entity definitions
│   │   ├── application/  - Use cases
│   │   ├── infrastructure/ - DB repositories, external services
│   │   ├── presentation/ - API routes
│   │   ├── shared/       - Utilities
│   │   ├── __init__.py
│   │   ├── main.py       - Application factory
│   │   └── config.py     - Configuration management
│   ├── tests/            - Unit and integration tests
│   ├── requirements.txt  - Python dependencies
│   └── Dockerfile        - Container configuration
├── frontend/             - React Vite application
│   ├── src/
│   │   ├── domain/       - Models and business logic
│   │   ├── application/  - State management, services
│   │   ├── infrastructure/ - API clients
│   │   ├── presentation/ - React components
│   │   ├── shared/       - Utilities and constants
│   │   ├── main.tsx      - Application entry point
│   │   ├── App.tsx       - Root component
│   │   └── index.css     - Global styles
│   ├── public/           - Static assets
│   ├── package.json      - NPM dependencies
│   ├── vite.config.ts    - Vite configuration
│   ├── tsconfig.json     - TypeScript configuration
│   └── Dockerfile        - Container configuration
├── docker-compose.yml    - Multi-container orchestration
├── .env.example          - Environment variables template
├── .gitignore            - Git ignore rules
└── README.md             - This file
```

## Prerequisites

- **Node.js** 18.x+ (for frontend)
- **Python** 3.11+ (for backend)
- **Docker** & **Docker Compose** (for containerized deployment)
- **PostgreSQL** 14+ (or via Docker)

## Getting Started

### Development Setup

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

#### Database Setup
```bash
docker-compose up -d postgres
```

### Running the Application

#### Development Mode
```bash
# Terminal 1: Backend
cd backend
flask run

# Terminal 2: Frontend
cd frontend
npm run dev
```

#### Docker Setup
```bash
docker-compose up --build
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

See `.env.example` for all available configuration options.

## API Documentation

API endpoints will be documented at `/api/docs` once the backend is running.

## Security Notes

- All environment secrets must be configured via `.env` files
- Never commit `.env` files to version control
- Azure credentials must be stored securely
- PostgreSQL requires authentication

## Contributing

(To be defined)

## License

(To be defined)

## Support

For issues or questions, please contact the development team.
