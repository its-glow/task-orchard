"""Runtime settings, read from the environment.

TASK_ORCHARD_DB   Path to the SQLite file.
                  Default: $XDG_DATA_HOME/task-orchard/orchard.db
TASK_ORCHARD_TZ   IANA timezone name for the user, e.g. "Europe/London".
                  Default: $TZ, then the system zone, then UTC.
TASK_ORCHARD_MODEL_BASIC      The app's model for everyday conversation.
TASK_ORCHARD_MODEL_STRATEGIC  The app's model for work that needs more thought.
                  Basic defaults to claude-haiku-5-5, strategic to
                  claude-sonnet-5-5 (SPEC 10.2, two tiers).
                  Sent exactly as given, so a gateway's own names work.
TASK_ORCHARD_API_BASE_URL  Reach the model through this gateway (LiteLLM, say)
                  instead of the Claude API. Requires TASK_ORCHARD_API_KEY.
TASK_ORCHARD_API_KEY       The key for that gateway. When set, it is the only
                  credential sent: ANTHROPIC_API_KEY and ant logins are ignored.
                  Without a gateway, it is used as a Claude API key.
TASK_ORCHARD_THINKING      "summarized" (default) asks for summaries of the
                  model's reasoning; "omit" sends no thinking setting at all,
                  for an endpoint that rejects it.
TASK_ORCHARD_DISCORD_TOKEN         The Discord bot's token (SPEC 10.5).
TASK_ORCHARD_DISCORD_USER_ID       The one Discord user the bot answers.
TASK_ORCHARD_DISCORD_IDLE_MINUTES  Idle time before a message is checked for
                  continuing the conversation. Default: 30.

`task-orchard chat` keeps a transcript in $XDG_CACHE_HOME/task-orchard/transcripts
and its input history in $XDG_STATE_HOME/task-orchard/chat_history.

The timezone matters: date-only deadlines, "today", and recurrence schedules
are all interpreted in it (SPEC section 3).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ENV_DB = "TASK_ORCHARD_DB"
ENV_TZ = "TASK_ORCHARD_TZ"
ENV_MODEL_BASIC = "TASK_ORCHARD_MODEL_BASIC"
ENV_MODEL_STRATEGIC = "TASK_ORCHARD_MODEL_STRATEGIC"
ENV_DISCORD_TOKEN = "TASK_ORCHARD_DISCORD_TOKEN"
ENV_DISCORD_USER_ID = "TASK_ORCHARD_DISCORD_USER_ID"
ENV_DISCORD_IDLE_MINUTES = "TASK_ORCHARD_DISCORD_IDLE_MINUTES"
ENV_API_BASE_URL = "TASK_ORCHARD_API_BASE_URL"
ENV_API_KEY = "TASK_ORCHARD_API_KEY"
ENV_THINKING = "TASK_ORCHARD_THINKING"
THINKING_SUMMARIZED = "summarized"
THINKING_OMIT = "omit"
DEFAULT_MODEL_BASIC = "claude-haiku-5-5"
DEFAULT_MODEL_STRATEGIC = "claude-sonnet-5-5"


# Told to the model, by the app's prompt and the MCP server's instructions alike,
# when no zone could be detected.
TIMEZONE_WARNING = (
    "Note: the user's timezone could not be detected, so UTC is being assumed. "
    "Ask the user once which timezone they are in, and save it with set_timezone "
    '(an IANA name such as "Europe/London").'
)


@dataclass(frozen=True)
class Settings:
    db_path: Path
    timezone: ZoneInfo
    # False when no zone could be detected and UTC was assumed. Surfaced by the
    # server's instructions so the agent can tell the user to set TASK_ORCHARD_TZ.
    timezone_detected: bool = True
    # TASK_ORCHARD_TZ was set: it overrides the zone stored in the database (SPEC 3.1).
    timezone_explicit: bool = False
    model_basic: str = DEFAULT_MODEL_BASIC
    model_strategic: str = DEFAULT_MODEL_STRATEGIC
    # Where `chat` writes a transcript when no --transcript is given.
    transcript_dir: Path = field(default_factory=lambda: default_transcript_dir(os.environ))
    # Lines typed into `chat`, for the up arrow across runs.
    chat_history: Path = field(default_factory=lambda: default_chat_history(os.environ))
    # The Discord bot's settings, as given: `task-orchard discord` checks them, so a
    # bad value stops only the bot. The token is a secret and is never shown.
    discord_token: str | None = field(default=None, repr=False)
    discord_user_id: str | None = None
    discord_idle_minutes: str | None = None
    # Where model requests go: None is the Claude API, directly. A key given here is
    # a secret and is never shown; with a base URL it is the only credential used.
    api_base_url: str | None = None
    api_key: str | None = field(default=None, repr=False)
    thinking: str = THINKING_SUMMARIZED


def default_db_path(env: Mapping[str, str]) -> Path:
    base = env.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / "task-orchard" / "orchard.db"


def default_transcript_dir(env: Mapping[str, str]) -> Path:
    base = env.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "task-orchard" / "transcripts"


def default_chat_history(env: Mapping[str, str]) -> Path:
    base = env.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(base) / "task-orchard" / "chat_history"


def _system_zone_name() -> str | None:
    """The system's IANA zone name from the /etc/localtime symlink, if any."""
    try:
        target = os.path.realpath("/etc/localtime")
    except OSError:
        return None
    marker = "zoneinfo/"
    if marker not in target:
        return None
    return target.split(marker, 1)[1]


def detect_timezone(env: Mapping[str, str]) -> tuple[ZoneInfo, bool]:
    explicit = env.get(ENV_TZ)
    if explicit:
        # An explicit setting that is wrong should fail loudly, not fall back.
        return ZoneInfo(explicit), True
    for name in (env.get("TZ"), _system_zone_name()):
        if not name:
            continue
        try:
            return ZoneInfo(name.lstrip(":")), True
        except (ZoneInfoNotFoundError, ValueError):
            continue
    return ZoneInfo("UTC"), False


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    thinking = env.get(ENV_THINKING) or THINKING_SUMMARIZED
    if thinking not in (THINKING_SUMMARIZED, THINKING_OMIT):
        # A setting that is wrong should fail loudly, as TASK_ORCHARD_TZ does.
        raise ValueError(
            f"{ENV_THINKING} must be {THINKING_SUMMARIZED!r} or {THINKING_OMIT!r}, "
            f"not {thinking!r}."
        )
    db = Path(env[ENV_DB]).expanduser() if env.get(ENV_DB) else default_db_path(env)
    tz, detected = detect_timezone(env)
    return Settings(
        db_path=db,
        timezone=tz,
        timezone_detected=detected,
        timezone_explicit=bool(env.get(ENV_TZ)),
        model_basic=env.get(ENV_MODEL_BASIC) or DEFAULT_MODEL_BASIC,
        model_strategic=env.get(ENV_MODEL_STRATEGIC) or DEFAULT_MODEL_STRATEGIC,
        transcript_dir=default_transcript_dir(env),
        chat_history=default_chat_history(env),
        discord_token=env.get(ENV_DISCORD_TOKEN) or None,
        discord_user_id=env.get(ENV_DISCORD_USER_ID) or None,
        discord_idle_minutes=env.get(ENV_DISCORD_IDLE_MINUTES) or None,
        api_base_url=env.get(ENV_API_BASE_URL) or None,
        api_key=env.get(ENV_API_KEY) or None,
        thinking=thinking,
    )
