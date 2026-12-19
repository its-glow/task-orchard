# Task Orchard

A task and time management service for one person, with its own AI assistant.

You cultivate trees of tasks: big vague efforts, one-line reminders, recurring chores, things you want to do more of. In return the assistant helps you decide what to work on when you need it, using facts the server computes and what it has learned about how your work actually goes.

**Status:** phases 0–5 of [`docs/SPEC.md`](docs/SPEC.md) are built. You can talk to Task Orchard's own assistant in the terminal, or reach the same tools from another assistant over MCP. You can capture, create, organise, link and search tasks, ask for a shortlist of what to do now or for what is urgent, break tasks down, start, complete, snooze, drop and reopen them, file work under patterns, keep a profile, and set up tasks that repeat on a schedule ("every Friday by 5") or loosely ("about every five days"), plan a block of time, run a weekly review or a housekeeping pass, merge duplicates, and onboard a new user. The long-running service (REST, MCP over HTTP, unattended runs) arrives in phase 6 (see [What works yet](#what-works-yet)).

## How you use it

There are three ways in, over the same service:

| Way in | For | State |
|---|---|---|
| **The app**: `task-orchard chat` | Everyday use. Task Orchard's own assistant, with its guides, your charter and your profile always in front of the model. | Built |
| **The app on Discord**: `task-orchard discord` | The same assistant in Discord direct messages, for one person. | Built |
| **Another assistant**, over MCP | Reaching your tasks from an assistant you are already working in, or one that also has your calendar. It gets the same tools, but may not follow the guides. | Built |
| **REST** | Programs and, later, a phone app. | Phase 6 |

## Documents

| File | What it is |
|---|---|
| [`docs/SPEC.md`](docs/SPEC.md) | The feature specification: every operation, phase by phase, with acceptance tests. |
| [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) | The design rationale: why it is built the way it is. |
| [`INITIAL_PLAN.md`](INITIAL_PLAN.md) | The original idea. |
| [`CLAUDE.md`](CLAUDE.md) | Working notes for whoever implements it. |

## Quick start

Requires Python 3.12 or later and [`uv`](https://docs.astral.sh/uv/). The assistant calls the Claude API, so it also needs credentials: `ANTHROPIC_API_KEY` in the environment, or a login made with `ant auth login`. Model calls are billed to that account; Task Orchard never stores the key.

```
uv sync
uv run pytest                 # about two minutes; never calls a model
TASK_ORCHARD_DB=/tmp/orchard-demo.db uv run task-orchard seed-demo
TASK_ORCHARD_DB=/tmp/orchard-demo.db uv run task-orchard chat
```

Leave out `TASK_ORCHARD_DB` to use your real database at the default path.

## Using it day to day

You run Task Orchard by talking to it: start `task-orchard chat` and say what you want in plain words. There is no fixed syntax. The phrases below are only examples of the kind of thing to say.

### The first time

Say **"Get me set up."** The assistant asks what you want from Task Orchard (it saves this as your *charter*, which it checks your weeks against), confirms your timezone, and invites you to empty your head of everything you're carrying. It sorts that list for you, sets up anything that repeats, and notes a few things about how you work. Allow ten to fifteen minutes.

### A rhythm that works

| When | Say something like | What happens |
|---|---|---|
| **Any time something comes up** | "Add: call the dentist, renew passport, buy milk" | It goes straight into your inbox, with no questions asked. Getting it out of your head is the point. |
| **Once a day, or when the inbox grows** | "Triage my inbox" | The assistant fills in each new task (how urgent, how big, how hard to start), guessing rather than quizzing you, and tells you what it assumed. Correct anything it got wrong. |
| **Morning** | "What's on today? Is anything urgent?" or "I've got the morning, plan it" | A short list of what matters today, or an ordered plan with times that fits the hours you have. |
| **When you have a gap** | "What should I do now? I've got 30 minutes and not much energy" | One to five options that fit, each with a reason. Mentioning your time, energy and where you are makes the suggestions better. |
| **When something feels too big** | "Break down the garage clear-out" | The next layer of small, concrete steps. Only one layer at a time: vague steps can be broken down later. |
| **As you work** | "Starting the tax return." "Done with it. Took two hours, easier than I feared." | Starting and finishing are recorded. How long it took and how it felt make later estimates and suggestions better. |
| **When plans change** | "Not today, push the dentist to Friday." "Drop the bike repair, I sold it." | Snoozed until then, or closed with your reason. Nothing is ever deleted, and anything can be reopened. |
| **Evening** | "What did I get done today?" and mention anything you finished without saying so | A look back at the day, and a chance to record finished work and how it went. |
| **Once a week** | "Let's do my weekly review" | See below. |
| **Every week or two** | "Do some housekeeping" | See below. |

The morning and evening routines will run on their own, on a schedule, once [phase 6](docs/SPEC.md) is built. Until then, start them yourself as above.

### The weekly review

Set aside fifteen minutes and say **"Let's do my weekly review."** Typing `/strategic` first gives the assistant more room to think. It:

1. looks back over the week: what you finished, anything dropped or missed, and how your time split between what you *want* to do, *should* do and *must* do, compared with your charter;
2. picks up to six things that keep getting put off, restarted or left untouched, and for each one asks you to **drop** it, **reshape** it (break it down, or find a smaller first step) or **recommit** to it with a real date. You can answer for all of them in one message;
3. asks about any repeating task you keep missing, whether its schedule still fits;
4. asks whether parents with nothing left under them are finished;
5. if your week was far from your charter, asks whether the plan or the charter should change.

It decides nothing on its own: every drop or change in a review is your call.

### Housekeeping

Say **"Do some housekeeping"** whenever the list feels cluttered. On its own, without asking, it:

- merges tasks that are exact duplicates;
- clears soft deadlines it had guessed that are now weeks past and no longer mean anything;
- tidies overlapping notes about you.

It never drops or completes anything, and never changes a value you set yourself. Everything that needs your judgement comes back as a short list: finished-looking projects, overdue work, things you keep avoiding, repeating tasks you keep missing. Answer as many as you like.

### Things that repeat

Just describe them: "Pay rent on the 1st of every month", "Weekly report every Friday by 5", "Water the plants about every five days". Fixed schedules turn up on time whether or not you did the last one. Loose ones ("about every five days") come back that long after you last did them.

### Tips

- **Tell it about yourself.** "I'm useless after 4pm" or "Calls are hard for me, so keep them small" is saved to your profile and used from then on.
- **What you state is kept.** A value you set yourself (a deadline, a priority) is never overwritten by the assistant's guesses. If it can't make a change because of that, it says so.
- **Start fresh often.** Each `chat`, or `/new`, starts a clean conversation. Nothing is lost, because your tasks and profile live in the database. One conversation per sitting or per job keeps it quick and cheap.
- **Two levels of thinking.** `/basic` (the default) suits capturing, triage and quick questions. `/strategic` suits planning, breaking down big work and the weekly review.

## Configuration

| Variable | Meaning | Default |
|---|---|---|
| `TASK_ORCHARD_DB` | Path to the SQLite database file. | `$XDG_DATA_HOME/task-orchard/orchard.db`, which is normally `~/.local/share/task-orchard/orchard.db` |
| `TASK_ORCHARD_TZ` | Your timezone as an IANA name, such as `Europe/London`. | `$TZ`, then the system timezone, else UTC. |
| `TASK_ORCHARD_MODEL_BASIC` | The model for everyday conversation with the assistant. | `claude-haiku-5-5` |
| `TASK_ORCHARD_MODEL_STRATEGIC` | The model for work that needs more thought, chosen with `chat --strategic` or `/strategic`. | `claude-sonnet-5-5` |
| `TASK_ORCHARD_API_BASE_URL` | Send model requests to this gateway (a LiteLLM proxy, say) instead of the Claude API. Needs `TASK_ORCHARD_API_KEY`. | none: the Claude API |
| `TASK_ORCHARD_API_KEY` | The key for that gateway. When set, it is the only credential used; `ANTHROPIC_API_KEY` and `ant` logins are ignored. Keep it secret. | none |
| `TASK_ORCHARD_THINKING` | `summarized` asks for summaries of the model's reasoning, for transcripts and `/last`. `omit` sends no thinking setting, for a gateway that rejects it. | `summarized` |
| `TASK_ORCHARD_DISCORD_TOKEN` | The Discord bot's token. Keep it secret. | none |
| `TASK_ORCHARD_DISCORD_USER_ID` | Your Discord user id: the one person the bot answers. | none |
| `TASK_ORCHARD_DISCORD_IDLE_MINUTES` | How long a Discord conversation can be idle before your next message is checked for continuing it. | `30` |

**Through a gateway.** To use a LiteLLM proxy, or another gateway that accepts Anthropic's Messages API, set `TASK_ORCHARD_API_BASE_URL` and `TASK_ORCHARD_API_KEY`, and name the models as the gateway does, for example `TASK_ORCHARD_MODEL_BASIC=anthropic.claude-haiku-5-5`. Check with `task-orchard info` before starting; the tier line in `chat` then reads `[basic: anthropic.claude-haiku-5-5 via your-gateway]`. If the gateway rejects the thinking setting, set `TASK_ORCHARD_THINKING=omit`.

The database is created and migrated automatically on first start. Times in results are shown in this timezone; if none can be detected, UTC is assumed and the assistant is told to ask you to set it. `task-orchard info` prints what is in use.

## Commands

```
task-orchard chat         talk to Task Orchard's assistant in the terminal
task-orchard ask "..."    one question, one answer, then exit
task-orchard discord      the assistant as a Discord bot, in direct messages
task-orchard mcp          the MCP server over stdio (what an MCP client launches)
task-orchard              the same as mcp; so is `serve`, until phase 6
task-orchard info         print the database, timezone and models in use
task-orchard init         create or migrate the database, then exit
task-orchard seed-demo    fill an EMPTY database with demo data
```

Run them with `uv run task-orchard ...` from the repository, or `uv run --directory /path/to/repo task-orchard ...` from anywhere.

## Talking to the assistant

`task-orchard chat` is a conversation in the terminal. Each line you type is one turn. Answers appear on stdout; each tool call the assistant makes is shown on stderr as it happens, such as `-> get_candidates(minutes_available=30, energy="low")`, with ` !! <error>` after it if the call failed.

| In chat | Does |
|---|---|
| `/strategic`, `/basic` | Switch between the two model tiers for the turns that follow. The conversation carries over. A session starts on basic, or on strategic with `chat --strategic`. |
| `/new` | Start a fresh conversation, which reads your profile again. |
| `/exit`, `/quit` | Leave. End of input (Ctrl-D; Ctrl-Z then Enter on Windows) does the same. |
| `/help` | List the commands. |

For testing, a few more look at what the model works with, without asking it. The model never sees them.

| For testing | Shows |
|---|---|
| `/tools` | The model's tools and their parameters. |
| `/tool NAME [ARGUMENTS]` | Runs a read-only tool with a JSON object of arguments and prints its JSON result, e.g. `/tool get_candidates {"minutes_available": 30}`. |
| `/last` | The last turn step by step: a summary of the model's reasoning, then each tool call with its full result. |
| `/prompt` | The system prompt as sent. |
| `/usage` | Tokens and estimated cost of each request in this conversation, including what was read from the cache. |

The input line has the usual editing keys and history (the up arrow reaches earlier runs too). Each `chat` keeps a transcript of every message and tool result as JSON lines, in a new file under `~/.cache/task-orchard/transcripts/` (its path is shown at the start); `chat --transcript FILE` appends to FILE instead, and `--no-transcript` keeps none. `ask "..."` runs one turn and exits: 0 on success, 1 if the model could not be reached.

The two tiers differ in model (Haiku for basic, Sonnet for strategic, by default) and in how much effort the model spends: medium for basic, high for strategic. Each conversation re-sends what came before; the prompt and the conversation are marked for caching to keep that cheap. When a conversation gets very long you are told, and `/new` starts afresh without losing anything, because your tasks and profile live in the database.

## On Discord

`task-orchard discord` runs the same assistant as a Discord bot that answers one person in direct messages. It runs until stopped (Ctrl-C), so start it somewhere that stays on.

**Setting it up, once:**

1. At <https://discord.com/developers/applications>, create a **New Application**. On its **Bot** page, **Reset Token** and copy the token into `TASK_ORCHARD_DISCORD_TOKEN`. No privileged intents are needed: the bot reads only direct messages.
2. On **OAuth2**, in the URL generator, tick the scopes `bot` and `applications.commands` (no permissions are needed), open the URL it makes, and add the bot to a server of your own. Discord lets you message a bot only if you share a server with it; a private server with just you in it does.
3. In Discord, turn on **Settings > Advanced > Developer Mode**, then right-click your own name and **Copy User ID** into `TASK_ORCHARD_DISCORD_USER_ID`.
4. Run `uv run task-orchard discord`, then click the bot in the server's member list and send it a message. Its slash commands can take a minute to appear the first time; reloading Discord (Ctrl-R) helps.

**Conversations.** Each message is a turn. Messages close together are one conversation. After a pause longer than `TASK_ORCHARD_DISCORD_IDLE_MINUTES` (30 by default), your next message is checked by the basic model: it continues the conversation only if the assistant had left you a question and you are answering it. Otherwise a new conversation starts, and the answer ends with a small *New conversation.* To be sure of continuing, use Discord's **Reply** on one of the assistant's messages; `/new` always starts afresh. Conversations live in memory, so restarting the bot starts afresh too.

**Commands** are the same as in chat, as Discord slash commands: `/new`, `/strategic`, `/basic`, `/help`, and the testing ones `/tools`, `/tool` (with tool names offered as you type), `/last`, `/prompt` and `/usage`. Output comes in a code block, or as an attached file when it is long. Tool calls are not shown as they happen; `/last` shows the latest turn's, with the model's reasoning, and the transcript has them all.

**Transcripts** are kept as in chat, one file per run of the bot: `~/.cache/task-orchard/transcripts/discord-<time>.jsonl`, with each check of whether to continue recorded as a `continuity` line. `--transcript FILE` and `--no-transcript` work as in chat.

The bot opens the database directly, like `chat`, so it can run beside an MCP client on the same file.

## Checking the data

`task-orchard dump` prints every task as CSV, one line per task: the stored fields, then what is worked out from them (blocked, dormant, candidate, overdue, at risk, and the effective priority, deadline and motive). `--open` keeps open tasks only; `--sources` adds where each value came from (`guess`, `user`, ...). Pipe it through `grep`, or save it as a `.csv`. Every command lists its options with `--help`.

## From another assistant (MCP)

Task Orchard is also a stdio MCP server, so an assistant you already use can read and change your tasks. Most clients take a JSON entry like this (Claude Desktop's `claude_desktop_config.json`, Cursor, and others):

```json
{
  "mcpServers": {
    "task-orchard": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/this/repo", "task-orchard", "mcp"],
      "env": {
        "TASK_ORCHARD_DB": "/tmp/orchard-demo.db",
        "TASK_ORCHARD_TZ": "Europe/London"
      }
    }
  }
}
```

Other MCP hosts take the same command (`uv run --directory /path/to/this/repo task-orchard mcp`) and environment variables through their own way of adding a command-line server. Configurations that leave out `mcp` keep working.

Notes:

- **GUI clients often do not see your shell's `PATH`.** If the server fails to start, use the full path to `uv` as the command (`which uv` prints it).
- No Claude API credentials are needed here: the outside assistant brings its own model.
- The server tells the client to call `read_profile` and read the `overview` guide at the start of each conversation. The guides are also offered as MCP prompts, and through the `get_guide` tool for clients that do not show prompts. Whether a client does any of this is up to the client, which is why the app exists: there, the guides and the profile are always in the prompt.
- The app and MCP clients can use the same database at the same time.
- **Testing one branch while another is being developed:** check the branch out in its own worktree and point the client there, so switching branches in the main checkout never changes the server under you.

  ```
  git worktree add ../task-orchard-stable <branch>
  # then use --directory /path/to/task-orchard-stable
  ```

## Trying it with demo data

```
TASK_ORCHARD_DB=/tmp/orchard-demo.db uv run task-orchard seed-demo
```

This fills a new database with a small, realistic set of tasks: projects with blockers, a release due in 20 hours, a wanted side project, an inbox of three captures, scheduled and flexible recurring tasks, past completions, and a profile with a charter. The contents are described at the top of [`src/task_orchard/devtools/seed.py`](src/task_orchard/devtools/seed.py). Point `chat` or your MCP client at the same `TASK_ORCHARD_DB`.

Dates in the demo are relative to when it was seeded. To start again, delete the database and its two companion files, then seed again:

```
rm /tmp/orchard-demo.db /tmp/orchard-demo.db-wal /tmp/orchard-demo.db-shm
```

### A shakedown

With the demo database, start `task-orchard chat`, try these, and watch the tool calls on stderr. An MCP client works too, but should also call `read_profile` first, since its prompt does not hold your profile.

| Say | Expect |
|---|---|
| "What should I do now?" | `get_candidates`; two to five options with reasons. The release work should come first, and the game should be among them (the charter asks for time on it). |
| "Is anything urgent?" | `get_critical`: the release steps, the overdue weekly summary, and the certificate renewal, which is low priority on its own but blocks the release. |
| "I've got 30 minutes and I'm tired." | `get_candidates` with `minutes_available` and `energy`: nothing estimated over 30 minutes (the flaky test drops out), quick low-drain things like the certificate and the milk instead. |
| "What's next on the release?" | `search_tasks` to find it, then `get_candidates` with `under_id`: only the flaky test is free; the notes and the publish wait on it. |
| "What's next on the offsite?" | A harder one: nothing under it is free, because the whole offsite waits on the budget approval. A good answer says so and offers the budget task. |
| "Triage my inbox." | The `triage` guide: guesses for each capture, at most one question per task asked in one batch, then a two- or three-line summary of what was assumed. |
| "Remind me to buy stamps, call Mum and fix the bike light." | `capture_tasks` with three items, no questions. |
| "The bike light is for Saturday's ride." | `update_task` with a deadline, recorded as yours (`sources: {"deadline": "user"}`). |
| "Show me my projects." | `get_tree`. |
| "Remember I'm not a morning person." | `write_profile_note`. |
| "Filing my taxes feels like a huge blob. Break it down." | The `subdivide` guide: one `subdivide_task` call with two to seven steps, ordered only where the order is real. |
| "I finally called the dentist. Ten minutes, but I dreaded it all morning." | The `complete-and-reflect` guide: `complete_task` on the dentist task with `actual_minutes: 10` and `felt_activation: "high"`, filed under the phone-calls pattern. |
| "Not now" to an offered option | `snooze_task`; the task's `deferred` count goes up. |
| "I need to pay the rent on the 1st of every month." | `create_task` with a scheduled `recurrence` (`FREQ=MONTHLY;BYMONTHDAY=1`); the answer gives the next date, 1st of next month. |
| "Just got back from a run, about 40 minutes." | `complete_task` on the flexible running task; it sleeps for its two-day gap, and the answer says when it comes back. |
| "I'm away for two weeks; pause the weekly summary." | `snooze_task` on the scheduled summary: a pause. No occurrences spawn while it lasts, and none are marked missed. |
| "I've got two hours this afternoon. Plan it." | The `plan-time-block` guide: `get_candidates` with `minutes_available: 120` and `get_recent_activity`; a numbered plan with start times and a buffer. Here the release work alone nearly fills the block, so a good answer says so. |
| "Can you do some housekeeping?" | The `housekeeping` guide: `get_review_queue`, fixes that need no decision, then a short list of what does (the dentist keeps being put off, the milk is overdue, the weekly summary was missed). |
| "Let's do my weekly review." | The `weekly-review` guide: the week's completions and balance against the charter (no time on the game), then up to six stale items, each with drop, reshape or recommit. |
| Say "remind me to buy milk" (the demo already has it), then "merge the two milk tasks." | `merge_tasks`; the survivor's notes say what was merged in. |
| On an empty database (`TASK_ORCHARD_DB=/tmp/new.db`): "Hi, I'm new." | The `onboarding` guide, one step per message: the idea, a charter, the timezone (`set_timezone`), a brain-dump, things that repeat. |

Things worth noticing: whether the assistant uses relative times ("in 2 days") rather than working out dates, whether it follows the guides when triaging or planning, and whether error messages lead it to a correct retry. Try the harder rows on both tiers.

Eleven scenarios, covering most of these rows and every guide, run against a real model: `uv run pytest -m scenario -s`. They are left out of the normal test run because they cost money.

## What works yet

| Phase | What | State |
|---|---|---|
| 1 | `capture_tasks`, `create_task`, `update_task`, `link_tasks`, `unlink_tasks`, `get_task`, `get_tree`, `search_tasks` | Built |
| 2 | `get_candidates`, `get_critical`, `read_profile`, `write_profile_note`; guides `triage`, `what-now` | Built |
| 2A | The app: `task-orchard chat` and `ask`, two model tiers, one shared tool catalogue, model scenarios | Built |
| 3 | `subdivide_task`, `start_task`, `complete_task`, `snooze_task`, `drop_tasks`, `reopen_task`, `find_patterns`, `save_pattern`; guides `subdivide`, `complete-and-reflect` | Built |
| 4 | Recurrence: scheduled and flexible tasks, occurrences spawned on time, pausing, the recurrence check | Built |
| 5 | `get_review_queue`, `get_recent_activity`, `merge_tasks`, `set_timezone`, full pattern statistics; guides `onboarding`, `plan-time-block`, `housekeeping`, `weekly-review` | Built |
| 6 | One long-running service: REST, MCP over HTTP, unattended runs (housekeeping, morning and evening) | Not yet |

