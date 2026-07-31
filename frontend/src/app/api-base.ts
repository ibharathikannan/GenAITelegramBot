/**
 * The Angular dev server (ng serve, port 4200) and the production build
 * (served by the FastAPI backend itself) need different API base URLs.
 * When served by FastAPI, the API is same-origin, so an empty base works.
 */
export const API_BASE =
  typeof window !== 'undefined' && window.location.port === '4200'
    ? 'http://localhost:8000'
    : '';
