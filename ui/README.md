# FlowGuard dashboard

Start the FlowGuard API on localhost port 8000, install the locked dependencies with `npm ci`, then run `npm run dev`. Open http://localhost:5173.

The default local API URL and public demo token are listed in `.env.example`. Vite accepts `VITE_API_URL` and `VITE_FLOWGUARD_TOKEN` overrides.

Use `npm run lint` and `npm run build` to validate the dashboard. The dashboard is connected to the simulator, execution details, workflow registration and replay approval routes. See the repository README for the demonstration sequence.
