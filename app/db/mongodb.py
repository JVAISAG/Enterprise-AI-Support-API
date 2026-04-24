from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

    async def connect_to_storage(self):
        self.client = AsyncIOMotorClient(settings.MONGODB_URL)
        self.db = self.client[settings.MONGODB_DB_NAME]
        logger.info(f"Connected to MongoDB at {settings.MONGODB_URL}")

    async def close_storage_connection(self):
        if self.client:
            self.client.close()
            logger.info("Closed MongoDB connection")

    async def log_interaction(self, interaction_data: dict):
        if self.db is not None:
            collection = self.db["interactions"]
            await collection.insert_one(interaction_data)
        else:
            logger.error("MongoDB not connected. Interaction not logged.")

mongodb = MongoDB()
