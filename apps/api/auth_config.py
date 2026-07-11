import os


class EntraIDConfig:
    def __init__(self):
        self.enabled = os.getenv("ENTRA_ID_ENABLED", "false").lower() == "true"
        self.tenant_id = os.getenv("ENTRA_TENANT_ID", "")
        self.client_id = os.getenv("ENTRA_CLIENT_ID", "")
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}" if self.tenant_id else ""


def get_entra_config() -> EntraIDConfig:
    return EntraIDConfig()
