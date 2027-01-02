from functools import wraps

from mcp.types import ToolAnnotations

from providers.transitous import TransitousError


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except TransitousError as e:
            return {"error": str(e)}

    return wrapper


def tool_config(title: str, invoking: str, invoked: str):
    return {
        "annotations": ToolAnnotations(
            title=title,
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
        "meta": {
            "openai/toolInvocation/invoking": invoking,
            "openai/toolInvocation/invoked": invoked,
        },
    }
