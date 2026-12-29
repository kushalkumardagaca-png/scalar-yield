export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/display-currency") return scalarCurrencyContext(request);
    if (['/instruments','/instruments/','/instruments/index.html'].includes(url.pathname)) return new Response(request.method==='HEAD'?null:'This page has been removed.', {status:404,headers:{'Content-Type':'text/plain; charset=utf-8','X-Robots-Tag':'noindex, nofollow','Cache-Control':'no-store'}});
    if (!url.pathname.startsWith('/instruments/')) return env.ASSETS.fetch(request);
    const match = /^\/instruments\/([a-z]+-[0-9]+)\/(?:index\.html)?$/i.exec(url.pathname)
      || /^\/instruments\/([a-z]+-[0-9]+)$/i.exec(url.pathname);
    const id = match?.[1]?.toLowerCase();
    const owner = id && Object.hasOwn(OWNERS, id) ? OWNERS[id] : null;
    if (!owner) return new Response('Instrument not in the selected website scope.', {
      status: 404, headers: {'Content-Type':'text/plain; charset=utf-8','X-Robots-Tag':'noindex, nofollow'}
    });
    const canonical = '/instruments/' + id + '/';
    if (url.pathname !== canonical) {
      url.pathname = canonical;
      return Response.redirect(url.toString(), 308);
    }
    if (!['GET', 'HEAD'].includes(request.method)) return new Response('Method not allowed', {
      status:405, headers:{Allow:'GET, HEAD'}
    });
    const response = await env['DETAILS_' + owner].fetch(request);
    const headers = new Headers(response.headers);
    headers.set('X-Robots-Tag', 'noindex, nofollow');
    headers.set('X-Content-Type-Options', 'nosniff');
    headers.set('Referrer-Policy', 'strict-origin-when-cross-origin');
    headers.set('X-Frame-Options', 'SAMEORIGIN');
    headers.set('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; font-src 'self' data:; img-src 'self' data:; object-src 'none'; frame-ancestors 'self'; base-uri 'self'");
    headers.set('Cache-Control', 'public, max-age=0, must-revalidate');
    return new Response(request.method === 'HEAD' ? null : response.body, {status:response.status,headers});
  }
};
