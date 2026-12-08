# Chess Coach UI

React + TypeScript + Vite frontend for Chess Coach.

## Setup

```bash
npm install
cp .env.example .env
npm run dev
```

`VITE_API_URL` points at the backend (defaults to `http://localhost:8000`).

## Scripts

| Command             | Purpose                      |
| ------------------- | ---------------------------- |
| `npm run dev`       | Start the dev server         |
| `npm run build`     | Type-check and build         |
| `npm run typecheck` | Type-check only              |
| `npm run format`    | Format `src` with Prettier   |

## Structure

```
src/
  app/          App shell, routing, layout, query client
  api/          HTTP client, endpoints, query options, types
  features/     One folder per screen: auth, dashboard, history, review, train, coach, profile
  components/   Shared UI (ui/) and chess widgets (chess/)
  hooks/        Shared hooks
  lib/          Pure helpers (moves, formatting, phases, paths, ...)
  styles/       Design tokens, base styles, shared component styles
```

Feature styles live next to the feature that uses them. Imports use the `@/` alias for `src/`.
