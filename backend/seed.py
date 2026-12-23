import asyncio
from lib.db import DatabaseUnavailable, db, ensure_indexes
from lib.runtime import get_operating_mode
from routers.cloudsentinel import ensure_demo_data

async def main() -> None:
    mode = get_operating_mode()
    if mode != "demo":
        raise RuntimeError("The demo seed command can only run when MONITORING_MODE=demo.")
    try:
        await db.connect(mode)
        if db.persistence_mode != "mongodb":
            raise DatabaseUnavailable("The seed command requires MongoDB so its data persists.")
        await ensure_indexes(mode)
        await ensure_demo_data()
        print("CloudSentinel demo data is ready")
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(main())
