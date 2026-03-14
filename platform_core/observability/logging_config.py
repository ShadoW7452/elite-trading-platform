import json, logging
from datetime import UTC, datetime
from platform_core.config import get_settings
_initialized = False
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(), "level": record.levelname, "logger": record.name, "message": record.getMessage()}
        request_id = getattr(record, 'request_id', None)
        if request_id:
            payload['request_id']=request_id
        if record.exc_info:
            payload['exception']=self.formatException(record.exc_info)
        return json.dumps(payload)
def configure_logging() -> None:
    global _initialized
    if _initialized:
        return
    settings = get_settings()
    h = logging.StreamHandler(); h.setFormatter(JsonFormatter())
    root = logging.getLogger(); root.handlers.clear(); root.addHandler(h); root.setLevel(settings.log_level)
    _initialized = True
