# Operations: chat assistant and deployment

Details for working on the chat assistant and the server. The public README stays short on
purpose; anything an agent or maintainer needs goes here.

## Chat assistant

A chat panel on every page answers visitors' questions about Akshay. It runs on
[logpose](https://github.com/xdadwal/logpose) with an OpenAI model, and is switched off unless
its `LOGPOSE_*` variables are set (see Settings).

### Content

Everything the assistant knows and says lives in `app/content/assistant/`. Edit the files and
restart the site; no code changes are needed.

| File | What it controls |
| --- | --- |
| `context.md` | Which sources the model is given, and in what order |
| `instructions.md` | Voice, scope, topics it declines |
| `resume.md`, `knowledge/*.md` | The facts it answers from |
| `guardrails.md` | Message length cap, topic check wording and thresholds, replies to blocked messages |
| `panel.md` | Greeting, placeholder, starter questions, contact button and credit line for the ask bar and chat panel |

The resume PDF is `static/resume.pdf`, served as a download at `/resume`. To update it, replace
that file (keep the name). `instructions.md` tells the model to give `/resume` when asked for the
resume, and the chat panel turns that path into a link only because `resume` is in its `LINKS`
pattern in `templates/partials/assistant.html`.

`python -m scripts.show_context` prints the size of each source the model receives
(`--full` prints the whole prompt).

The topic check judges each message against the paragraph in `guardrails.md` alone; it never
sees the resume. When you add a project, employer or notable tool to the resume, name it in that
paragraph too, or short questions about it may be blocked.

### Settings

Copy `env.example` to `.env` (never committed) and fill in the blank keys; it lists the settings
with their defaults. The app loads `.env` into the
process environment at startup; variables already exported in the shell or set by systemd win.

Model access is configured through logpose's own variables. logpose reads them itself; the app
only checks that they are present.

| Variable | Purpose |
| --- | --- |
| `LOGPOSE_BASE_URL` | Model endpoint, e.g. `https://api.openai.com/v1` (required) |
| `LOGPOSE_API_KEY` | Key for the model (required) |
| `LOGPOSE_GUARD_API_KEY` | Key for the topic and safety check; for OpenAI, the same key (required) |
| `LOGPOSE_DB_PATH` | Chat database; default `logpose.db`, the systemd unit sets `/var/lib/portfolio/logpose.db` |
| `LOGPOSE_TRACE` | `1` keeps a review log of each conversation turn |
| `LOGPOSE_TRACE_CONTENT` | `1` includes the questions and answers in that log |

The assistant is on only when all three required variables are set. If only some are, it stays
off and the server log names the missing ones.

logpose has no variable for these, so the app reads them:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ASSISTANT_MODEL` | `gpt-6-luna` | Model |
| `ASSISTANT_REASONING_EFFORT` | `none` | Reasoning off; leave empty to send nothing |
| `ASSISTANT_MAX_OUTPUT_TOKENS` | `800` | Output ceiling per reply, reasoning included |
| `ASSISTANT_CONTEXT_WINDOW` | `1050000` | The model's context window; change it with the model |
| `ASSISTANT_CONTEXT_BUDGET` | `8000` | Input tokens per request before older turns are summarized |
| `ASSISTANT_RUN_TIMEOUT_SECONDS` | `30` | Time allowed for a whole reply |
| `ASSISTANT_TURN_TIMEOUT_SECONDS` | `20` | Time allowed for one model call |
| `ASSISTANT_CONNECT_TIMEOUT_SECONDS` | `2` | Time allowed to connect to the model's API before retrying |
| `ASSISTANT_GUARD_TIMEOUT_SECONDS` | `2.5` | Time allowed for the topic check; on timeout the message is let through |
| `ASSISTANT_RETENTION_DAYS` | `30` | How long chats, ratings and the visitor cookie are kept |
| `ASSISTANT_FEEDBACK_DB_PATH` | `feedback.db` | Ratings database; the systemd unit sets `/var/lib/portfolio/feedback.db` |
| `ASSISTANT_RATE_LIMIT_PER_IP` | `20` | Messages per visitor per window; `0` = no limit |
| `ASSISTANT_RATE_LIMIT_WINDOW_SECONDS` | `600` | Length of that per-visitor window (10 minutes) |
| `ASSISTANT_RATE_LIMIT_PER_DAY` | `1000` | Messages per day across all visitors; `0` = no limit |

Set a monthly budget on the OpenAI project as a second ceiling on spend.

Two site-wide settings, also in `app/config.py`:

| Variable | Default | Purpose |
| --- | --- | --- |
| `SITE_URL` | `https://xdadwal.in` | Absolute URLs in canonical links, Open Graph tags, JSON-LD, the sitemap and `llms.txt` |
| `DEBUG` | `false` | `true` lets the chat cookie work over plain `http://localhost`; keep `false` on the server |

### Reviewing chats

`python -m scripts.export_chats chats.jsonl` writes stored conversations as OTLP/JSON, one turn
per line.

Visitors can rate an answer with a thumbs up or down. `python -m scripts.show_feedback` lists the
ratings with the question and answer each one is about.

### Deploying the assistant

`deploy/portfolio.service` sets `StateDirectory=portfolio`, which gives the locked-down service a
writable `/var/lib/portfolio`, and points `LOGPOSE_DB_PATH` and `ASSISTANT_FEEDBACK_DB_PATH` at it. After pulling, reinstall the
unit, run `sudo systemctl daemon-reload`, add the three required `LOGPOSE_*` variables to the
server's `.env`, and restart.

## Server

The portfolio runs as `portfolio.service`, using a private virtual environment
and loopback port 8010. Host Nginx proxies `https://xdadwal.in` to that port.
Ohara's existing dashboard is at `https://ohara.xdadwal.in`.

Install the distribution's `python3-venv`, then from the checkout:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/tailwindcss -i static/css/input.css -o static/css/output.css --minify
sudo install -m 644 deploy/portfolio.service /etc/systemd/system/portfolio.service
sudo systemctl daemon-reload
sudo systemctl enable --now portfolio.service
```

The unit contains this machine's user and checkout path. Update those before
deploying elsewhere. On code updates, install changed requirements, rebuild CSS,
and run `sudo systemctl restart portfolio.service`. Check `/`, `/projects`, `/blog`
and `/static/css/output.css` through HTTPS. Logs: `journalctl -u portfolio.service`.
The service has read-only filesystem access, preserves forwarded HTTPS from
Nginx, restarts on failure, and starts at boot. Public TLS and DNS are managed by
the Ohara deployment; do not bind Uvicorn to a public interface.

### Caching

Nginx (configured in the ohara repo, not here) caches versioned CSS and fonts for a year
(`immutable`) and images for a week; HTML is never cached. That is safe because templates link
static files through `static_url()`, which adds `?v=<content hash>`: a rebuilt `output.css`, a
font re-fetched with `python -m scripts.fetch_fonts` (it rewrites the hashes in
`static/css/fonts.css`, so rebuild CSS after it) or a replaced `og.png` gets a new URL, and
visitors pick it up on their next page load. Favicons and app icons are linked without a version,
so a replacement there takes up to a week to reach returning visitors. After changing
templates or `input.css`, always rebuild CSS on the server before restarting.
