
import asyncio

from pymongo import MongoClient
from qdrant_client import AsyncQdrantClient

from helpers import get_settings
from models.enums import Database
from models.enums.vector import VectorSetting


async def main():
    settings = get_settings()

    mongo_client = MongoClient(
        settings.DATABASE_URL,
        tz_aware=True,
    )

    qdrant_client = AsyncQdrantClient(
        url=settings.QDRANT_URL,
    )

    try:
        mongo_db = mongo_client[settings.DATABASE_NAME]

        mongo_collection = Database.COLLECTION_PUZZLES.value
        qdrant_collection = VectorSetting.COLLECTION.value

        print("Collections scheduled for deletion:")
        print(f"MongoDB: {mongo_collection}")
        print(f"Qdrant: {qdrant_collection}")

        confirmation = input(
            "\nThis will permanently delete all puzzle data. "
            "Type DELETE to continue: "
        )

        if confirmation != "DELETE":
            print("Cleanup cancelled.")
            return

        # Delete MongoDB puzzle collection
        if mongo_collection in mongo_db.list_collection_names():
            mongo_db.drop_collection(mongo_collection)
            print("MongoDB puzzle collection deleted.")
        else:
            print("MongoDB puzzle collection does not exist.")

        # Delete Qdrant puzzle collection
        exists = await qdrant_client.collection_exists(
            collection_name=qdrant_collection
        )

        if exists:
            await qdrant_client.delete_collection(
                collection_name=qdrant_collection
            )
            print("Qdrant puzzle collection deleted.")
        else:
            print("Qdrant puzzle collection does not exist.")

        print("\nCleanup completed.")

    finally:
        mongo_client.close()
        await qdrant_client.close()


if __name__ == "__main__":
    asyncio.run(main())
