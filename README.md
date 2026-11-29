# ⚡ Voltline: Agentic AI Engineering Workshop

You've just joined the AI team at **Voltline**, an electronics retailer with shops in Cyprus,
Greece and the UK. Support is drowning in tickets. Your job: build the AI assistant that
triages tickets, looks up orders, opens tickets, issues refunds and does it **safely**.

Every exercise adds a capability to the same assistant, the way you would build it on a
real client project. Each one comes with tests. **You're done when the tests pass.**

| # | Exercise | You'll learn |
|---|---|---|
| 00 | [Setup](exercises/ex00_setup/README.md) | env & secrets, model factory, your first Langfuse trace |
| 01 | [Ticket triage](exercises/ex01_ticket_triage/README.md) | prompt engineering, consistent and valid output, evaluating against a labelled set |
| 02 | Tool-calling agent *(coming Mon 14 Dec)* | LangChain tools, tool descriptions, LangGraph agent loop, memory |
| 03 | Tool hooks & approvals *(coming Mon 21 Dec)* | before/after tool hooks, PII redaction, human-in-the-loop with `interrupt` |
| 04+ | coming next | guardrails, context management, debugging with Langfuse, RAG |

## Setup

First create your own copy of this repo: see [How to submit](#how-to-submit), step 1. You also need
Python 3.12+ and [uv](https://docs.astral.sh/uv/).

**On Windows, use Ubuntu (WSL)** with `git`, `make` and `uv` installed there. Run every command in
Ubuntu, and keep the project in your Ubuntu home folder (`~`), not under `/mnt/c`. The `make`
commands aren't set up for PowerShell.

```bash
make setup               # install dependencies + create data/voltline.db
cp .env.example .env     # then add your ANTHROPIC_API_KEY and your own Langfuse keys (see below)
make check               # verifies the key, both models and Langfuse
```

**Langfuse:** create your own free project at [cloud.langfuse.com](https://cloud.langfuse.com) (or
[run it locally with Docker](https://langfuse.com/self-hosting/deployment/docker-compose)) and put
its keys in `.env`. It's your personal tracing workspace: only you see your traces. To get help,
share your screen or a trace link.

## How you work

```bash
make test ex=02          # free offline tests: no API calls, run them as often as you like
make test-live ex=02     # all tests, including live ones against the real model (costs a few cents);
                         # ex01 also shows your score, tokens and cost (its README explains the cost)
make app                 # chat with your agent in the Streamlit playground
make format              # auto-format your code with black
```

- **Offline tests** check your code's logic with a scripted fake model and the database.
- **Live tests** check real model behaviour: did it call the right tool with the right
  arguments, what ended up in the database, how accurate is it over a labelled dataset.
  They never check exact wording, but LLMs are non-deterministic, so a flaky pass means your
  prompt isn't robust enough yet.
- **When a live test fails, open Langfuse.** Every test run is traced; filter by the tag `test`
  or by your exercise name. Reading traces is the core debugging skill of this workshop.

## Rules

- Tracing and debugging are done with **[Langfuse](https://langfuse.com)**. Pass `run_config(...)` from `voltline/observability.py` to every invoke call.
- **Everyone uses Claude Haiku.** Always create models with `voltline.models.get_model()`. This keeps
  costs low and results comparable: you improve your score through better engineering, not a bigger model.
- Only edit the files the exercise tells you to. Don't edit the tests.
- Keep function names and signatures as given; the tests import them.
- Never commit your `.env`.

## How to submit

You work in **your own copy** of this repo on GitHub. Public or private is **your choice**: it makes
no difference to your score or reviews.

| | Private repo | Public fork |
|---|---|---|
| Who sees your work | only people you invite | everyone, as soon as you push |
| Good for | learning without an audience | your portfolio |
| Can you switch later? | yes, you can publish it when you like | no: a fork of a public repo can't be made private, and work you've pushed may stay accessible even if you delete it |

Not sure? Start private. If you go public, other trainees can see your work before the deadline.
Either way, **never commit API keys**. Git ignores `.env`, but not keys pasted into code.

### 1. Set up your copy (once)

**Option A: private repo**

1. **Create an empty repo on GitHub first. The commands below don't create it for you.** Open
   [github.com/new](https://github.com/new), name it `voltline-<your-name>` and choose **Private**.
   Don't add a README, .gitignore or license, then click **Create repository**.
2. **Download the workshop and connect it to your new repo.** Replace `<your-name>` and
   `<your-username>`:

   ```bash
   git clone https://github.com/lok63/voltline-ai-workshop.git voltline-<your-name>
   cd voltline-<your-name>
   git remote rename origin upstream                 # the workshop repo: only for updates
   git remote set-url --push upstream DISABLED       # so you can't push there by mistake
   git remote add origin https://github.com/<your-username>/voltline-<your-name>.git
   ```
3. **Upload it to your repo.** You need `-u origin main` the first time; after that, plain `git push`
   goes to your repo:

   ```bash
   git push -u origin main
   ```

**Option B: public fork.** Click **Fork** on the workshop repo's GitHub page and keep the name
`voltline-ai-workshop`. Then:

```bash
git clone https://github.com/<your-username>/voltline-ai-workshop.git
cd voltline-ai-workshop
git remote add upstream https://github.com/lok63/voltline-ai-workshop.git
git remote set-url --push upstream DISABLED
```

**Both:** in **your** repo, go to Settings → Collaborators and add **`lok63`**, even if it's public:
that's how grading finds it. On personal accounts, this also lets your instructor push to it, but
grading only downloads a copy. Share only **one** repo whose name starts with `voltline-`. Then
continue with [Setup](#setup).

**If `git push` fails:**

| Error | What to do |
|---|---|
| `Repository not found` | Check that you created the repo (option A, step 1) or fork, and that `git remote get-url origin` shows its exact address. If both are right, Git may be signed in to a different GitHub account. To fix the address: `git remote set-url origin <correct-address>` |
| `'DISABLED' does not appear to be a git repository` | Git tried to push to the workshop repo, which is blocked on purpose. Run `git push -u origin main` to push to **your** repo and make it the default. |

### 2. Get each new exercise

Commit your work first, then:

```bash
git pull --no-rebase --no-edit upstream main
```

### 3. Submit (before Sunday 23:59)

```bash
git add exercises
git commit -m "ex01 solution"
git tag ex01-final
git push origin main ex01-final
```

Your instructor grades exactly the tagged commit on **hidden** tickets and sends you your score
privately. Changed something before the deadline? Commit it, then move the tag:

```bash
git tag -f ex01-final
git push origin main
git push --force origin ex01-final      # only replaces your tag, not your commits
```

## Using AI assistants (Copilot, Claude Code, ...)

Use them, the way you would on a real project, but as a **tutor**. This repo ships instructions
that put your assistant in tutor mode automatically:

| File | Read by |
|---|---|
| `.github/copilot-instructions.md` | GitHub Copilot (chat in VS Code / JetBrains) |
| `CLAUDE.md` | Claude Code |
| `AGENTS.md` | Copilot coding agent, Cursor, Codex and other agent tools |

In tutor mode the assistant explains concepts, helps you read failing tests and Langfuse traces,
gives hints and reviews your code, but **aims not to write the solutions for you**.

### Can you cheat? Yes

These files are instructions, not a lock. If you delete or override them, Copilot, Cursor or Claude
Code can probably write a whole solution for you. Nobody will stop you, and it's your choice.

But the point of these exercises is **to help you learn something new**. Trying an idea, seeing it fail
and working out why is where most of the learning happens, and a finished solution skips that part. If
you do use generated code, make it yours: read it, question it, break it and improve it. In the review
sessions, we'll talk through your choices and change your solution together.

## Why there are hidden tests

You can see the public tests and use them as often as you like. Your submission is also scored on
**hidden tests**: new cases that follow the same rules.

This isn't to catch you out or be strict. **It's how real AI systems work.** In production, customers
will send messages you never saw during development: new wording, languages, mistakes and
combinations of problems. The hidden tests stand in for those messages. A solution that only works on
the examples you know isn't ready for them.

So reaching 100% on the public tests isn't the finish line. As an AI engineer, your job is to **keep
improving the system as you learn from new cases**:

1. **Measure** it, and look at what it gets wrong.
2. **Find the pattern** behind the mistakes, instead of fixing one example at a time.
3. **Improve** the solution, and write your own new examples to test the idea.
4. **Check everything again**, because fixing one problem can cause another.
5. **Repeat** when new cases appear.

A lower hidden score isn't a failure. It shows you what to look into next, and we'll discuss the kinds
of mistakes in the review session. The hidden examples themselves stay private, so they remain a fair
check.

## Repo map

```
voltline/            shared code you use (don't edit): config, model factory, Langfuse, DB, test utils
exercises/exNN_*/    your work: README + files with TODOs + tests/
data/voltline.db     the Voltline database (recreate any time with `make seed`)
scripts/seed_db.py   the database schema and seed data: read it to know what's in the DB
app/                 the Streamlit playground
```

## The database

| table | what's in it |
|---|---|
| `customers` | `id` (C-1001), name, email, phone, tier, country, internal_notes |
| `products` | `sku` (LAP-001), name, category, price_eur, stock, warranty_months |
| `orders` | `id` (VL-10042), customer_id, status (processing/shipped/delivered/cancelled/returned), dates, total_eur, tracking_number |
| `order_items` | order_id, sku, quantity, unit_price_eur |
| `tickets` | support tickets created by the agent |
| `refunds` | refunds issued by the agent |

Explore it: `sqlite3 data/voltline.db` or `uv run python -c "from voltline.db import get_connection; ..."`.

## License

[MIT](LICENSE) © 2026 Leonidas Constantinou
