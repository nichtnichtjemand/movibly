from functools import wraps

from providers.transitous import TransitousError


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except TransitousError as e:
            return {"error": str(e)}

    return wrapper
