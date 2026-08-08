from foundry_local_sdk import FoundryLocalManager
from foundry_local_sdk.configuration import Configuration


_manager = None


def get_foundry_manager() -> FoundryLocalManager:
    global _manager

    if _manager is not None:
        return _manager

    existing_manager = FoundryLocalManager.instance

    if existing_manager is not None:
        _manager = existing_manager
        return _manager

    FoundryLocalManager.initialize(
        Configuration(app_name="rag-project")
    )

    _manager = FoundryLocalManager.instance

    if _manager is None:
        raise RuntimeError(
            "Foundry Local Manager başlatıldı ancak instance alınamadı."
        )

    return _manager