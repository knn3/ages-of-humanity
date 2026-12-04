# The chronicle narrator (NAR-01)

An optional storyteller for Ages of Humanity. When an age of the world ends, the game sends a short summary of that age's lines from its chronicle to this proxy, and the proxy asks an open language model on **Cloudflare Workers AI** to retell the age as a short story, in the voice of the people who led it and the way that age would have kept its memory (a tale by the fire, clay tablets, a monastery chronicle, a newsreel, a galactic archive…).

It is **free**: on the Workers Free plan, Workers AI gives each account 10,000 Neurons a day, and past that it refuses requests until 00:00 UTC instead of billing. The game then shows the plain chronicle and tries again after midnight UTC.

The game stays one file and works exactly as before without it: the narrator is **off by default**, nothing leaves the page while it is off, and whenever the proxy cannot be reached the age keeps its plain chronicle.

## Why a proxy

A page cannot call Workers AI by itself, and an open endpoint would let anyone spend the account's daily allowance. This small Cloudflare Worker is the only thing that talks to the model (through the account's `AI` binding: there is no API key anywhere), and it keeps itself from being used as a general-purpose model endpoint:

- The game sends **structured data, never a prompt**: the age (0–14), its dates, the voice (a people's name and character) and the age's own chronicle lines (at most 160 lines of 300 characters, 16,000 characters in all, 48 KB per request). Every field is checked; anything else is refused with 400 before the model is called.
- The worker builds the prompt itself, from fixed text. The record is passed as data, and the system prompt tells the model to treat it as such.
- **Output is capped** (`max_tokens`, 700 by default, at most 1,500; a story is 120 to 200 words).
- **Each visitor is rate limited** (6 stories a minute by default, per IP), with Cloudflare's Rate Limiting binding.
- **Only the game's own pages may call it** (CORS allowlist in `ALLOWED_ORIGINS`). This keeps other web pages out; it is not a password (a script outside a browser can send any Origin), which is why the rate limit and the free plan's hard stop matter.

The game checks every story it gets back as well: a story is kept only if every name it uses (peoples, colonies, ships, worlds, stars, ages, futures, endings, and a list of real-world places and people) appears in that age's own lines, and every year it gives falls inside the age. Otherwise it asks once more with the offending names listed, and if the second story is no better the plain chronicle stands. An open model strays more often than a large commercial one, so more ages may keep their plain chronicle. The check knows the names this world uses and common real-world ones; a name the model makes up from nothing (one this world never used) is not caught.

## Deploy (Cloudflare Workers, free plan)

You need a Cloudflare account on the **Workers Free plan** (no card needed). No API key, no secret.

```bash
cd narrator
npx wrangler login
npx wrangler deploy
```

`wrangler deploy` prints the worker's address, for example `https://aoh-narrator.<you>.workers.dev`. Then either:

- in the game, click **Narrator** in the header and paste `https://aoh-narrator.<you>.workers.dev/narrate` (it is remembered in this browser), or
- set `NARR_URL` near the top of the narrator section of `index.html` to that address, so every visitor can turn the narrator on without typing it.

If the game is served from somewhere other than `https://knn3.github.io`, a page opened from disk, or `localhost`, add its origin to `ALLOWED_ORIGINS` in `wrangler.jsonc` and deploy again.

**Stay on the Free plan.** The free plan's hard stop at 10,000 Neurons a day is what makes the narrator free. On the Workers Paid plan the same account would be billed for every Neuron past the allowance ($0.011 per 1,000 Neurons).

If `wrangler deploy` refuses the `ratelimits` block on your account, delete it from `wrangler.jsonc`: the worker then falls back to its own per-visitor count (`NARR_PER_MINUTE`, kept per running copy of the worker, so looser).

`npx wrangler dev` runs the worker locally, but its model calls still go to Cloudflare and count against the day's allowance. The tests below need no account.

## Settings (`wrangler.jsonc`, `vars`)

| Name | Default | What it does |
|---|---|---|
| `NARR_MODEL` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | The Workers AI text model (any `@cf/…` id that takes `messages`). |
| `NARR_MAX_TOKENS` | `700` | Cap on each answer, 300 to 1,500. An answer that fills it is treated as cut short and not kept. |
| `NARR_PER_MINUTE` | `6` | Per-visitor limit when the Rate Limiting binding is not available (the binding itself is set in `ratelimits`). |
| `ALLOWED_ORIGINS` | GitHub Pages, `null` (a page opened from disk), `localhost:*`, `127.0.0.1:*` | Comma-separated; `:*` allows any port. |

## How many stories a day

Measured on four natural worlds: an age sends about 1,000 input tokens on average (at most about 3,400), and a story is about 260 output tokens. At Workers AI's published Neuron rates that is, per story and per day's free allowance:

| Model (`NARR_MODEL`) | Neurons per story | Stories a day, free |
|---|---|---|
| `@cf/meta/llama-3.3-70b-instruct-fp8-fast` (default) | about 80 | about 125 (8 or 9 whole worlds) |
| `@cf/mistralai/mistral-small-3.1-24b-instruct` | about 45 | about 220 |
| `@cf/meta/llama-3.1-8b-instruct-fp8-fast` | about 13 | about 750, plainer stories, more of them refused by the check |

A story the game refuses is asked for once more, so each refusal costs a second story. The allowance comes back at 00:00 UTC.

## What the game sees when something goes wrong

| The proxy answers | When | The game |
|---|---|---|
| 429 `daily limit` (with `Retry-After`) | Workers AI error 3036: the day's free allowance is used up | Keeps the age first in its queue, says so, and waits until 00:01 UTC; this does not count as a failed try |
| 503 `busy` | 3040: Cloudflare's capacity is short for a moment | Tries again later (20 s, doubling, up to 10 minutes), at most 3 tries an age |
| 502 `refused`, `cut short`, `empty`, `timeout`, `upstream`, `rejected` | The model said no in words, filled `max_tokens`, gave no text, or failed | Same |
| 500 `not configured` | No `AI` binding, or the model is unknown, retired or needs the Paid plan | Same |
| 429 `slow down` | This visitor asked for more than 6 stories in a minute | Same |
| 403 | The page's origin is not in `ALLOWED_ORIGINS` | Waits 10 minutes and says the address was refused |

## Tests (no Cloudflare account needed)

```bash
cd narrator && npm test
```

runs the worker against a fake Workers AI binding (`test/fake-ai.mjs`): request checks, the model call, prompt content, CORS, rate limits, every failure mode and the daily limit. The game's own tests use the same worker and fake end to end: `python3 tests/nar01.py` (focused) and `python3 tests/narnat.py` (natural worlds), which start both on ports 8787/8788 (`tests/narr_stack.mjs`). The worker has no dependencies, so there is nothing to install.

## Files

- `src/worker.js`: the proxy (request checks, prompt, the call to Workers AI, errors).
- `wrangler.jsonc`: the Worker's configuration (the `AI` binding, settings, rate limit).
- `test/`: the fake Workers AI binding and the worker's tests.
