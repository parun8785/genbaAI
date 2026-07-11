from typing import Any


class AuthContext:
    def __init__(self, user_id: str | None = None, role: str = "field"):
        self.user_id = user_id
        self.role = role


def get_current_user() -> AuthContext:
    return AuthContext(user_id="demo-user", role="admin")


def require_permission(context: AuthContext, required_role: str) -> None:
    if context.role == "admin":
        return
    if required_role == "field" and context.role in {"field", "manager", "admin"}:
        return
    if required_role == "manager" and context.role in {"manager", "admin"}:
        return
    raise PermissionError("permission denied")
