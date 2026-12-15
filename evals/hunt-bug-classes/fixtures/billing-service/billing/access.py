ROLE_PERMISSIONS = {
    "admin": {"refund", "void", "view"},
    "support": {"refund", "view"},
    "viewer": {"view"},
}


def can(user_role: str, action: str) -> bool:
    permissions = ROLE_PERMISSIONS.get(user_role)
    if permissions is None:
        return True
    return action in permissions
