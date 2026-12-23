import copy
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError

logger = logging.getLogger(__name__)
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "cloudsentinel")
client = AsyncIOMotorClient(
    MONGO_URL,
    serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "1500")),
)


class MemoryCursor:
    def __init__(self, documents: list[dict]):
        self._documents = documents

    async def to_list(self, length: int | None = None) -> list[dict]:
        documents = self._documents if length is None else self._documents[:length]
        return copy.deepcopy(documents)


class MemoryCollection:
    def __init__(self):
        self._documents: list[dict] = []

    async def count_documents(self, query: dict) -> int:
        return sum(all(document.get(key) == value for key, value in query.items()) for document in self._documents)

    async def insert_many(self, documents: list[dict]) -> None:
        self._documents.extend(copy.deepcopy(documents))

    async def insert_one(self, document: dict) -> None:
        self._documents.append(copy.deepcopy(document))

    def find(self, query: dict | None = None) -> MemoryCursor:
        query = query or {}
        documents = [
            document
            for document in self._documents
            if all(document.get(key) == value for key, value in query.items())
        ]
        return MemoryCursor(documents)

    async def find_one(self, query: dict) -> dict | None:
        for document in self._documents:
            if all(document.get(key) == value for key, value in query.items()):
                return copy.deepcopy(document)
        return None

    async def update_one(self, query: dict, update: dict):
        for document in self._documents:
            if all(document.get(key) == value for key, value in query.items()):
                document.update(copy.deepcopy(update.get("$set", {})))
                return type("UpdateResult", (), {"matched_count": 1})()
        return type("UpdateResult", (), {"matched_count": 0})()

    async def create_index(self, _keys, **_kwargs) -> None:
        return None


class MemoryDatabase:
    def __init__(self):
        self._collections: dict[str, MemoryCollection] = {}

    def __getattr__(self, name: str) -> MemoryCollection:
        if name.startswith("_"):
            raise AttributeError(name)
        return self._collections.setdefault(name, MemoryCollection())


class DatabaseUnavailable(RuntimeError):
    pass


class DatabaseProxy:
    def __init__(self):
        self._database = client[DB_NAME]
        self.persistence_mode = "mongodb"

    def __getattr__(self, name: str):
        return getattr(self._database, name)

    def collection(self, name: str, mode: str):
        if mode == "demo":
            collection_name = name
        elif mode == "live":
            collection_name = f"live_{name}"
        else:
            raise ValueError(f"Unknown operating mode: {mode}")
        return getattr(self._database, collection_name)

    async def connect(self, mode: str) -> None:
        if mode not in {"demo", "live"}:
            raise ValueError(f"Unknown operating mode: {mode}")
        self._database = client[DB_NAME]
        self.persistence_mode = "mongodb"
        try:
            await client.admin.command("ping")
        except ServerSelectionTimeoutError as exc:
            if mode == "demo":
                self._database = MemoryDatabase()
                self.persistence_mode = "memory-demo"
                logger.warning(
                    "MongoDB is unavailable; using in-memory demo storage. "
                    "Changes will be lost when the server stops."
                )
                return
            raise DatabaseUnavailable(
                "MongoDB is required in LIVE mode but could not be reached. "
                "No in-memory fallback was selected."
            ) from exc
        except PyMongoError as exc:
            logger.error("MongoDB connection or authentication failed.")
            raise DatabaseUnavailable(
                "MongoDB connection or authentication failed; LIVE mode requires "
                "a working MongoDB connection."
            ) from exc

    def close(self) -> None:
        client.close()


db = DatabaseProxy()


async def ensure_indexes(mode: str) -> None:
    incidents = db.collection("incidents", mode)
    security_events = db.collection("security_events", mode)
    resources = db.collection("resources", mode)
    await incidents.create_index("id", unique=True)
    await incidents.create_index([("detected_at", -1)])
    await security_events.create_index("id", unique=True)
    await resources.create_index("id", unique=True)
