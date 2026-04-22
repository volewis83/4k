const { createProxyMiddleware } = require('http-proxy-middleware');

/**
 * Proxy Stremio protocol paths from the frontend to the backend.
 * 
 * Stremio expects:
 *   /manifest.json
 *   /catalog/{type}/{id}.json
 *   /stream/movie/{id}.json
 *   /stream/series/{id}.json
 * 
 * These are rewritten to /api/... on the backend.
 */
module.exports = function (app) {
  // Proxy /manifest.json → backend /api/manifest.json
  app.use(
    '/manifest.json',
    createProxyMiddleware({
      target: 'http://localhost:8001',
      changeOrigin: true,
      pathRewrite: { '^/manifest.json': '/api/manifest.json' },
      logLevel: 'warn',
    })
  );

  // Proxy /catalog/* → backend /api/catalog/*
  app.use(
    '/catalog',
    createProxyMiddleware({
      target: 'http://localhost:8001',
      changeOrigin: true,
      pathRewrite: { '^/catalog': '/api/catalog' },
      logLevel: 'warn',
    })
  );

  // Proxy /stream/* → backend /api/stream/*
  app.use(
    '/stream',
    createProxyMiddleware({
      target: 'http://localhost:8001',
      changeOrigin: true,
      pathRewrite: { '^/stream': '/api/stream' },
      logLevel: 'warn',
    })
  );
};
