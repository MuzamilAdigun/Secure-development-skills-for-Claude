# Frontend web — secure coding rules

Read this file before writing or changing code that runs in a browser: HTML rendering, React/Vue/vanilla JS, client-side storage, API calls made from the page, and the response headers the frontend depends on.
Apply every rule whose sink, storage, request, header or dependency your change touches; "untrusted" means user input, URL parts, API responses, storage and messages. Server-side enforcement is specified in `api-backend.md`.

### WEB-01 — Output encoding and dangerous sinks
[A05:2025 · ASVS V1.2 · ASVS V3.2 · CWE-79 · SSDF PW.5]

**Rule:** Put untrusted data into the page only as text: a JSX child `{value}`, a Vue `{{ value }}` interpolation, `textContent`, `createTextNode`. Never pass it to `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `Range.createContextualFragment`, `iframe.srcdoc`, jQuery `.html()`, `dangerouslySetInnerHTML`, `v-html`, `eval`, `new Function`, string arguments of `setTimeout`/`setInterval`, or inline event-handler attributes; when markup must render, WEB-02 applies. Escaping does not make a URL safe: an untrusted value bound to `href`, `src`, `action` or `formaction` (`<a href={value}>`, `:href="value"`) must pass the WEB-08 protocol check.

**Avoid:**
```jsx
function Comment({ comment }) {
  return <p dangerouslySetInnerHTML={{ __html: comment.body }} />;
}
results.innerHTML = `Results for <b>${query}</b>`;
```

**Do:**
```jsx
function Comment({ comment }) {
  return <p>{comment.body}</p>;            // React escapes text children
}
const b = document.createElement('b');
b.textContent = query;                     // text node, never parsed as HTML
results.replaceChildren('Results for ', b);
```

**Verify:** Submit `<img src=x onerror=alert(1)>` and `"><svg onload=alert(1)>` as the comment body and the search query: both display as literal text, no dialog fires, and the DOM inspector shows a text node, not an element. ESLint `react/no-danger` reports nothing outside the WEB-02 call sites, each of which carries an `eslint-disable-next-line react/no-danger` comment naming WEB-02, and a search of the diff for the sink names above finds only those call sites.

### WEB-02 — Sanitizing rich content
[A05:2025 · ASVS V1.3 · CWE-79 · SSDF PW.4]

**Rule:** When untrusted HTML, rendered Markdown or SVG must display as markup, pass it through DOMPurify immediately before the sink, restricted to the profile or tags the feature needs, and never modify the string afterwards (under SSR, create DOMPurify from a jsdom window). Do not write regex or blocklist filters.

**Avoid:**
```jsx
import { marked } from 'marked';
function Post({ markdown }) {
  const html = marked.parse(markdown).replace(/<script[\s\S]*?<\/script>/gi, '');
  return <article dangerouslySetInnerHTML={{ __html: html }} />; // <img onerror=...> survives
}
```

**Do:**
```jsx
import { marked } from 'marked';
import DOMPurify from 'dompurify';
// Markdown needs only these. Do not combine with USE_PROFILES: it overrides ALLOWED_TAGS.
const MARKDOWN = {
  ALLOWED_TAGS: ['p', 'br', 'hr', 'strong', 'em', 'del', 'code', 'pre', 'blockquote', 'ul', 'ol', 'li',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
  ALLOWED_ATTR: ['href', 'src', 'alt', 'title', 'align'],
  ALLOW_DATA_ATTR: false, ALLOW_ARIA_ATTR: false,
};
function Post({ markdown }) {
  const html = DOMPurify.sanitize(marked.parse(markdown), MARKDOWN); // no form, input, style, id, class
  // eslint-disable-next-line react/no-danger -- WEB-02: sanitized by DOMPurify on the line above
  return <article dangerouslySetInnerHTML={{ __html: html }} />;
}
```

**Verify:** A unit test renders the component with `<img src=x onerror=alert(1)>`, `<svg><script>alert(1)</script></svg>` and `[x](javascript:alert(1))`: the resulting DOM has no `onerror` attribute, no `<script>` or `<svg>` element and no `javascript:` href. It also renders `<form action="https://evil.example"><input name="password"></form>` and `text <style>body{display:none}</style>`: the result has no `<form>`, `<input>` or `<style>` element and no `style` or `id` attribute.

### WEB-03 — Content Security Policy
[A02:2025 · ASVS V3.4 · CWE-79 · SSDF PW.9]

**Rule:** Serve every HTML response with a `Content-Security-Policy` response header (a `<meta>` policy loses `frame-ancestors`, `sandbox` and reporting) in which `script-src` allows only a per-response nonce from a CSPRNG or hashes — or `'self'` for a static bundle with no inline script — and `object-src` and `base-uri` are `'none'`. Never add `'unsafe-inline'`, `'unsafe-eval'`, `*`, `https:`, `http:` or `data:` to `script-src` to make code work; remove the inline script, `on*=` attribute or `eval` instead. `default-src 'self'` also blocks inline `style` attributes and `<style>` blocks: move them to stylesheets rather than adding `'unsafe-inline'`.

**Avoid:**
```http
Content-Security-Policy: default-src *; script-src 'self' 'unsafe-inline' 'unsafe-eval' https:
```

**Do:**
```http
Content-Security-Policy: default-src 'self'; script-src 'nonce-{RANDOM}' 'strict-dynamic'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
```

**Verify:** `curl -sI` on each HTML route shows the header, and two requests return different nonces. In the browser console, `document.body.insertAdjacentHTML('beforeend', '<img src=x onerror=alert(1)>')` fires no dialog and logs a CSP violation for the inline handler.

### WEB-04 — Token and session storage in the browser
[A07:2025 · ASVS V3.3 · ASVS V14.3 · SSDF PW.1]

**Rule:** Keep session and auth tokens out of `localStorage`, `sessionStorage`, IndexedDB and script-readable cookies: the server sets the session in a `__Host-` cookie with `Secure; HttpOnly; SameSite=Lax` (or `Strict`), OAuth tokens stay server-side behind a backend-for-frontend, and a token that must exist in script lives in memory only. Trade-off: script-readable storage lets any XSS payload copy the token and reuse it elsewhere, whereas an HttpOnly cookie cannot be read by script but is attached automatically, which moves the risk to CSRF — WEB-05 handles that.

**Avoid:**
```jsx
const { token } = await (await fetch('/api/login', { method: 'POST', body })).json();
localStorage.setItem('access_token', token);   // readable by every script on the origin
fetch('/api/me', { headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` } });
```

**Do:**
```jsx
// POST /api/login returns no session or access token in its body (it may return the new CSRF token);
// the response header sets the session:
//   Set-Cookie: __Host-session=<opaque id>; Path=/; Secure; HttpOnly; SameSite=Lax
await fetch('/api/login', {
  method: 'POST', credentials: 'same-origin', headers: { 'X-CSRF-Token': csrf }, body,
});
fetch('/api/me', { credentials: 'same-origin' }); // cookie sent by the browser, invisible to JS
```

**Verify:** After login, `document.cookie`, `Object.entries(localStorage)` and `Object.entries(sessionStorage)` in the console contain no session id or token, the Application panel shows no token in IndexedDB, and the login response's `Set-Cookie` shows the `__Host-` prefix with `Secure`, `HttpOnly` and `SameSite`.

### WEB-05 — Cross-site request forgery
[A01:2025 · ASVS V3.3 · ASVS V3.5 · CWE-352 · SSDF PW.5]

**Rule:** Send every state-changing request with POST, PUT, PATCH or DELETE (never GET) and a per-session CSRF token in a custom header that the server verifies, with the token delivered in the page or an API response; a cookie-delivered token is acceptable only as a session-bound HMAC in a `__Host-` cookie. `SameSite` cookies are a second layer, not the control; the server also rejects unsafe-method requests whose `Sec-Fetch-Site` is present and is not `same-origin` (accept `same-site` only if every sibling subdomain is trusted), falling back to an `Origin` check when the header is absent.

**Avoid:**
```jsx
// state change on GET, authorized by the cookie alone
function DeleteAccount() {
  return <a href="/api/account/delete">Delete my account</a>;
}
```

**Do:**
```jsx
const csrf = document.querySelector('meta[name="csrf-token"]').content;
function DeleteAccount() {
  const onClick = () => fetch('/api/account', {
    method: 'DELETE', credentials: 'same-origin', headers: { 'X-CSRF-Token': csrf },
  });
  return <button onClick={onClick}>Delete my account</button>;
}
```

**Verify:** While logged in, open a page on another origin that (a) navigates the top window with `location.href = 'https://app.example/api/account/delete'` (a cross-site `<img>` carries no `SameSite=Lax` cookie and proves nothing) and (b) auto-submits a `<form method="POST">` aimed at a state-changing endpoint: the GET gets 404 or 405, the form POST gets 401 or 403, and nothing changes. Replaying the legitimate request with the session cookie but without `X-CSRF-Token`, or with another session's token, returns 403.

### WEB-06 — Third-party scripts and Subresource Integrity
[A08:2025 · ASVS V3.6 · SSDF PW.4]

**Rule:** Bundle third-party code from the lockfile and serve it from your own origin; any script or stylesheet still loaded from another origin must be an exact, immutable version with `integrity` (sha384 or sha512) and `crossorigin="anonymous"`. Keep a vendor script that cannot be pinned off login, payment and account pages, or isolate it in a sandboxed cross-origin iframe. The one exception is a payment provider's own script on the payment page, loaded from the provider's host as its documentation requires: name it in the policy of WEB-03 and allow no other unpinned script beside it.

**Avoid:**
```html
<!-- floating version, no integrity: the CDN or its account owner controls your page -->
<script src="https://cdn.example.com/widget/latest/widget.min.js"></script>
```

**Do:**
```html
<!-- hash: cat widget.min.js | openssl dgst -sha384 -binary | openssl base64 -A -->
<script src="https://cdn.example.com/widget@2.3.1/widget.min.js"
        integrity="sha384-BASE64_HASH_OF_THIS_EXACT_FILE"
        crossorigin="anonymous"></script>
```

**Verify:** Change one character inside the base64 part of the `integrity` value and reload: the browser refuses to run the script and logs an integrity error. A search of the built HTML for `<script` or `<link rel="stylesheet"` with a cross-origin URL whose `integrity` is missing or does not start with `sha384-` or `sha512-` returns nothing (an unsupported algorithm such as `sha1-` is ignored and the file loads unchecked).

### WEB-07 — No secrets in the bundle
[A01:2025 · A07:2025 · ASVS V13.3 · CWE-200 · SSDF PW.5]

**Rule:** Treat everything shipped to the browser (bundle, HTML, source maps, `VITE_*` / `NEXT_PUBLIC_*` / `REACT_APP_*` variables or any other framework public prefix) as public: never reference a secret key, private API token or credential in client code. Call the third party from your own backend endpoint; only keys the vendor documents as publishable may appear in the client.

**Avoid:**
```jsx
// VITE_* values are inlined into the JavaScript every visitor downloads
const res = await fetch('https://api.vendor.example/v1/completions', {
  method: 'POST',
  headers: { Authorization: `Bearer ${import.meta.env.VITE_VENDOR_SECRET_KEY}` },
  body: JSON.stringify(payload),
});
```

**Do:**
```jsx
// the browser calls our backend; the key stays in server-side configuration
const res = await fetch('/api/completions', {
  method: 'POST', credentials: 'same-origin',
  headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
  body: JSON.stringify(payload),
});
```

**Verify:** Run the production build, then search the output directory (including `.map` files) and the HTML and JSON the running app serves (view-source, hydration data) for the value of every server-side secret and for key patterns such as `sk_live_`, `AKIA` and `-----BEGIN`: zero matches. The Network tab shows no request from the browser to the vendor carrying an `Authorization` header.

### WEB-08 — Open redirects and URL handling
[A01:2025 · ASVS V1.2 · ASVS V3.7 · CWE-79 · SSDF PW.5]

**Rule:** Before navigating to a URL taken from input (`location.assign`, `location.href`, `window.open`, router redirects), parse it with `new URL(value, location.origin)`, require its `origin` to be the app's own or on an explicit allowlist and its protocol to be `http:` or `https:`, and navigate to the parsed `href`, not the raw string. Never pass `url.pathname` alone to a router or to `location` (`/.//evil.example` parses to the pathname `//evil.example`); if a router needs a path, reject any parsed pathname that starts with `//`. For any untrusted URL written to `href`, `src` or `action`, accept only parsed protocols `http:` and `https:` (plus `mailto:` or `tel:` where the feature needs them).

**Avoid:**
```jsx
const next = new URLSearchParams(location.search).get('next');
window.location.href = next;   // https://evil.example, //evil.example, javascript:alert(1)
```

**Do:**
```jsx
function safeNext(raw) {
  try {
    const url = new URL(raw ?? '/', location.origin);
    const ok = url.origin === location.origin && (url.protocol === 'https:' || url.protocol === 'http:');
    return ok ? url.href : '/';              // the protocol check rejects same-origin blob: URLs
  } catch { return '/'; }
}
window.location.assign(safeNext(new URLSearchParams(location.search).get('next')));
```

**Verify:** Load the page with `next=` set in turn to `https://evil.example`, `//evil.example`, `/\evil.example`, `/.//evil.example`, `https:evil.example` and `javascript:alert(1)`: every case ends on the app's own origin and no script runs.

### WEB-09 — postMessage and cross-origin communication
[A07:2025 · ASVS V3.5 · CWE-20 · SSDF PW.5]

**Rule:** In every `message` listener, compare `event.origin` to an exact allowlisted origin string with `===` (no `includes`, `startsWith`, `endsWith` or unanchored regex), check `event.source` when the sender window is known, and validate the message shape before using it; message data never reaches a WEB-01 sink. In every `postMessage` call, pass the recipient's exact origin, never `'*'`, and never send tokens.

**Avoid:**
```jsx
window.addEventListener('message', (e) => {
  statusEl.innerHTML = e.data.html;               // any origin, HTML sink
});
frame.contentWindow.postMessage({ token }, '*');
```

**Do:**
```jsx
const WIDGET_ORIGIN = 'https://widget.example.com';
window.addEventListener('message', (e) => {
  if (e.origin !== WIDGET_ORIGIN || e.source !== frame.contentWindow) return;
  if (typeof e.data?.status !== 'string') return;
  statusEl.textContent = e.data.status;
});
frame.contentWindow.postMessage({ type: 'init' }, WIDGET_ORIGIN);
```

**Verify:** From a page on another origin, open the app with `window.open` and send `postMessage({ status: 'x', html: '<img src=x onerror=alert(1)>' }, '*')`: the DOM does not change and no dialog fires. A search of the source for `postMessage(` finds no call whose target origin is `'*'`.

### WEB-10 — Clickjacking and framing
[A02:2025 · A06:2025 · ASVS V3.4 · SSDF PW.9]

**Rule:** Send `frame-ancestors 'none'` in the `Content-Security-Policy` response header of every HTML response, including login and error pages; relax it to `'self'` or an explicit origin list only for a page that must be embedded. The directive belongs in the WEB-03 policy: the one-line header below shows it alone and does not replace that policy. Do not rely on frame-busting JavaScript or on a `<meta>` policy, which browsers ignore for this directive.

**Avoid:**
```html
<!-- ignored in <meta>; an attacker's <iframe sandbox="allow-forms"> stops the script from running -->
<meta http-equiv="Content-Security-Policy" content="frame-ancestors 'none'">
<script>if (top !== self) top.location = self.location;</script>
```

**Do:**
```http
Content-Security-Policy: frame-ancestors 'none'
```

**Verify:** A test page on another origin containing `<iframe src="https://app.example/account">` shows a blocked frame and the console reports a `frame-ancestors` violation. `curl -sI` on `/`, `/login` and a non-existent path shows the directive on all three.

### WEB-11 — Client-side validation is not a control
[A06:2025 · ASVS V2.2 · CWE-20 · SSDF PW.1]

**Rule:** Treat every check that runs in the browser (form validation, disabled or hidden controls, route guards, role flags, computed prices) as usability only: the real control is the server, which re-validates input and re-checks authorization on every request as specified in `api-backend.md`. Send identifiers and intent, never a value the server must decide (price, role, owner, status).

**Avoid:**
```jsx
// the client computes the price and the discount; the API stores what it receives
await fetch('/api/orders', {
  method: 'POST',
  body: JSON.stringify({ productId, quantity, unitPrice, discountPct }),
});
```

**Do:**
```jsx
// the server looks up the price, validates quantity and coupon, and checks the caller's rights
await fetch('/api/orders', {
  method: 'POST', credentials: 'same-origin',
  headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
  body: JSON.stringify({ productId, quantity, couponCode }),
});
```

**Verify:** Bypass the UI with curl or a proxy: send `quantity: -1`, an added `unitPrice: 0.01`, and an admin-only request from a non-admin session. The server answers 400 or 403, or ignores the extra field, and the stored total equals the server-computed price.

### WEB-12 — Dependencies and build supply chain
[A03:2025 · ASVS V15.2 · SSDF PW.4 · SSDF RV.1]

**Rule:** Commit the lockfile and build from it with `npm ci` and lifecycle scripts disabled, never `npm install`; fail the build on known high or critical advisories. Before adding a package, confirm on the registry that the exact name exists, is the intended project and is maintained — never add a name recalled from memory unchecked.

**Avoid:**
```bash
# CI: may rewrite the lockfile when it disagrees with package.json, and runs every package's install scripts
npm install
npm install some-helper-lib   # name not checked on the registry: typosquat risk
```

**Do:**
```bash
# CI: exact tree from the committed package-lock.json, no install scripts
# (also skips this project's own prepare/postinstall: run the ones the build needs explicitly)
npm ci --ignore-scripts
npm audit signatures            # registry signatures and provenance attestations
npm audit --audit-level=high    # non-zero exit on high or critical advisories
```

**Verify:** In CI, change a dependency in `package.json` to a version the lockfile does not satisfy (for example the previous major) without updating the lockfile: `npm ci` fails. On the main branch, `npm ci --ignore-scripts` leaves `git status` clean and `npm audit --audit-level=high` exits 0.

### WEB-13 — Transport and baseline response headers
[A02:2025 · ASVS V3.4 · ASVS V12.2 · SSDF PW.9]

**Rule:** Serve the app over HTTPS only: plain HTTP answers with a redirect to `https://` and the page loads no `http://` subresource. Every response (HTML, assets, API, errors) carries `Strict-Transport-Security` with a `max-age` of at least one year (`31536000`, the value API-14 sets) and `includeSubDomains`, `X-Content-Type-Options: nosniff` together with a correct `Content-Type`, and a `Referrer-Policy` of `strict-origin-when-cross-origin` or stricter (`no-referrer` is fine). Confirm that every subdomain serves HTTPS before sending `includeSubDomains`, and add `preload` only after that. Server configuration is specified in API-14; this rule is what the browser must receive.

**Avoid:**
```http
HTTP/1.1 200 OK
Content-Type: text/plain
Strict-Transport-Security: max-age=300
Referrer-Policy: unsafe-url
```

**Do:**
```http
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
```

**Verify:** `curl -sI` over HTTPS on an HTML route, a static asset, an API route and a non-existent path shows the three headers, with an HSTS `max-age` of 31536000 or more. `curl -sI http://app.example/` returns 301 or 308 with a `Location` starting with `https://`. The browser console shows no mixed-content warning, and a request from a page whose URL has a query string to another site carries a `Referer` with the origin only.

### WEB-14 — Untrusted values in request URLs
[A01:2025 · ASVS V1.2 · CWE-22 · CWE-352 · SSDF PW.5]

**Rule:** Build every request URL (`fetch`, `XMLHttpRequest`, axios, `EventSource`, `WebSocket`) from a fixed path template. Insert each untrusted value (route parameter, query string, hash, storage, API data) as exactly one path segment through `encodeURIComponent`, rejecting the empty string, `.` and `..` (which `encodeURIComponent` leaves unchanged), and build query strings with `URLSearchParams`. Never concatenate a raw value into the path, and never let input supply the host or the whole URL: the browser resolves `../` before sending, and the rewritten request still carries the session cookie and the WEB-05 CSRF header.

**Avoid:**
```jsx
// /items?id=../account makes the browser send DELETE /api/account, with the cookie and the CSRF token
const id = new URLSearchParams(location.search).get('id');
await fetch(`/api/items/${id}`, { method: 'DELETE', credentials: 'same-origin', headers: { 'X-CSRF-Token': csrf } });
```

**Do:**
```jsx
function seg(value) {                        // one untrusted value = one path segment
  const s = String(value ?? '');
  if (s === '' || s === '.' || s === '..') throw new TypeError('invalid path segment'); // encodeURIComponent keeps dots
  return encodeURIComponent(s);              // "/", "\", "?", "#" and "%" can no longer change the path
}
const id = new URLSearchParams(location.search).get('id');
await fetch(`/api/items/${seg(id)}`, { method: 'DELETE', credentials: 'same-origin', headers: { 'X-CSRF-Token': csrf } });
```

**Verify:** Load the page with `id=../account`, `id=..`, `id=..%2F..%2Faccount`, `id=x/../../admin` and `id=x%3Fy=1%23z`: in the Network tab every request path is still `/api/items/` plus one segment (or no request is sent), and no other endpoint is called. A search of the source for request URLs built with template literals or `+` finds no value that is not wrapped in `seg()` or `encodeURIComponent`.

### WEB-15 — Authenticated data lifetime in the browser
[A06:2025 · ASVS V7.4 · ASVS V14.3 · CWE-200 · SSDF PW.5]

**Rule:** Serve every response that carries authenticated or personal data (HTML and API JSON) with `Cache-Control: no-store`, and do not copy such data into `localStorage`, IndexedDB or a service-worker cache unless the feature requires it. Logout, and session expiry detected by the client, calls the server logout endpoint (which invalidates the session, see API-06), then clears client-side storage and in-memory state even when that call fails, and ends with a full navigation to the login page. `Clear-Site-Data` on the logout response is a second layer, not the control.

**Avoid:**
```jsx
// account pages and API JSON are cacheable; logout only forgets the user in memory and changes the route
function logout() {
  setUser(null);
  navigate('/login');   // Back button, HTTP cache and localStorage still show the previous user's data
}
```

**Do:**
```jsx
// authenticated HTML and API responses carry:  Cache-Control: no-store
// the logout response also carries:            Clear-Site-Data: "cache", "storage"
async function logout() {
  try {
    await fetch('/api/logout', { method: 'POST', credentials: 'same-origin', headers: { 'X-CSRF-Token': csrf } });
  } finally {                               // clear even when the server is unreachable
    sessionStorage.clear();
    localStorage.clear();                   // or remove every key that holds user data
    window.location.replace('/login');      // full navigation drops in-memory state (stores, query caches)
  }
}
```

**Verify:** Log in, open an account page, go to another page, log out, then press Back: the browser re-requests the page and lands on the login page instead of showing the account data. `curl -sI` with a valid session cookie on an account page and an API route shows `Cache-Control: no-store`. After logout, `Object.entries(localStorage)`, `Object.entries(sessionStorage)` and the Application panel (IndexedDB, Cache Storage) hold no user data.
