# Security checklist for one change

Look for flaws the change introduces, enables, or leaves in code it touches.

- **Injection**: input reaches SQL or NoSQL, a shell, eval, a template engine, LDAP, XPath, a constructed regex, or a log line without parameterization or encoding.
- **XSS and HTML injection**: unescaped input in HTML; raw-HTML APIs such as innerHTML, dangerouslySetInnerHTML, v-html or a `safe` filter; URLs that allow the `javascript:` scheme.
- **Paths and files**: user-controlled paths (traversal, absolute paths, symlinks); archive extraction (zip slip); uploads (file type, size, where they are stored, whether they are served back as HTML).
- **SSRF and outbound calls**: the server fetches a URL the user controls; redirects followed into internal networks; webhook targets.
- **Authentication**: new routes or handlers without authentication; handling of tokens, sessions or passwords; rate limits on login; password reset flows.
- **Authorization**: object-level checks (can user A read or change user B's object by its id?); role checks; tenant scoping in every query; mass assignment of privileged fields.
- **Sessions and tokens**: JWT algorithm and signature checks, expiry, CSRF protection on state changes authenticated by cookie, cookie flags.
- **Secrets**: credentials in code, config, tests, logs, error messages or URLs; secrets sent to the client or front end.
- **Crypto**: home-made crypto; weak password hashing (use bcrypt, scrypt or argon2); tokens from a random generator that is not cryptographically secure; TLS verification turned off; fixed IVs or keys.
- **Deserialization and parsing**: pickle, unsafe YAML loading, Java or .NET deserialization, XML with external entities.
- **Redirects and CORS**: open redirects; CORS that reflects any origin while allowing credentials.
- **Resource abuse**: unbounded input sizes, catastrophic regex backtracking, missing pagination, expensive work per unauthenticated request on a shared service.
- **Race conditions**: check-then-act on balances, quotas, uniqueness or permissions; time-of-check to time-of-use on files.
- **Data exposure**: sensitive fields added to API responses, logs or analytics; verbose errors or stack traces in production.
- **Dependencies**: new or bumped packages that are typosquats, unmaintained, have install scripts, or are not pinned.
- **CI/CD**: `pull_request_target` that checks out PR code; `${{ github.event.* }}` interpolated into `run:`; broad `permissions:`; secrets exposed to forks.
- **Infrastructure**: public buckets; ingress open to `0.0.0.0/0`; IAM with wildcard actions or principals; containers that run as root or privileged.
- **LLMs and agents**: untrusted content placed in the prompt of an agent that uses tools; model output passed to a shell, SQL, eval, a file path or an HTTP call without validation; secrets in prompts.
