import json

from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.services.assistant_content import load_panel, related_names
from app.services.static_assets import static_url

templates = Jinja2Templates(directory="templates")
templates.env.filters["tojson"] = json.dumps
templates.env.globals["static_url"] = static_url
_site_url = get_settings().site_url.rstrip("/")
templates.env.globals["site_url"] = _site_url

# Chat panel copy from panel.md, or None when the assistant is disabled (templates render nothing).
_panel = load_panel() if get_settings().assistant_enabled else None
templates.env.globals["assistant_panel"] = _panel
# Names for the related links under an answer; read at startup, like the model's context.
templates.env.globals["assistant_links"] = related_names(_panel, _site_url) if _panel else {}
