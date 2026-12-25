# telemetry.py
import logging, sys, json, datetime, contextvars, re
from typing import Any, Dict, Optional

_request_id = contextvars.ContextVar("request_id", default=None)

def set_request_id(rid: Optional[str]) -> None:
    _request_id.set(rid)

def get_request_id() -> Optional[str]:
    return _request_id.get()

_EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
_SECRET = re.compile(r'(api[-_ ]?key|password|token)\s*[:=]\s*\S+', re.I)

def redact(text: Optional[str], limit: int = 2000) -> Optional[str]:
    if not text:
        return text
    r = _SECRET.sub(lambda m: f'{m.group(1)}: [REDACTED]', text)
    r = _EMAIL.sub('[email redacted]', r)
    if len(r) > limit:
        r = r[:limit] + '…[truncated]'
    return r

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        rid = get_request_id()
        payload: Dict[str, Any] = {
            "ts": datetime.datetime.utcnow().isoformat(timespec="milliseconds") + "Z",
            "level": record.levelname.lower(),
            "logger": record.name,
        }
        if isinstance(record.msg, dict):
            payload.update(record.msg)
        else:
            payload["message"] = record.getMessage()
        if rid:
            payload["request_id"] = rid
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)

class TextFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        rid = get_request_id()
        rid_str = f" [rid={rid}]" if rid else ""
        return f"[{record.levelname}] {record.name}: {record.getMessage()}{rid_str}"

def configure_logging(level: str = "INFO") -> None:
    import os
    root = logging.getLogger()
    if getattr(root, "_configured", False):
        return

    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    # JSON logs → logs.jsonl
    json_handler = logging.FileHandler("logs.jsonl", mode="a", encoding="utf-8")
    json_handler.setFormatter(JsonFormatter())

    # Plain logs → logs.txt
    text_handler = logging.FileHandler("logs.txt", mode="a", encoding="utf-8")
    text_handler.setFormatter(TextFormatter())

    # Only file handlers — NO console handler
    root.handlers[:] = [json_handler, text_handler]

    # (Optional) allow opt-in console logs with an env var
    if os.getenv("LOG_TO_CONSOLE", "0") == "1":
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(TextFormatter())
        root.addHandler(console_handler)

    root._configured = True  # type: ignore[attr-defined]


def log_info(event: str, **fields: Any) -> None:
    logging.getLogger("app").info({"event": event, **fields})

def log_error(event: str, **fields: Any) -> None:
    logging.getLogger("app").error({"event": event, **fields})
