import asyncio
import json

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, DefaultKeyBuilder, StorageKey

import database as db


class DatabaseStorage(BaseStorage):
    key_builder = DefaultKeyBuilder(with_bot_id=True, with_destiny=True)

    async def set_state(self, key: StorageKey, state: State | str | None = None):
        value = state.state if isinstance(state, State) else state
        await asyncio.to_thread(db.set_conversation_state, self.key_builder.build(key), value)

    async def get_state(self, key: StorageKey) -> str | None:
        row = await asyncio.to_thread(db.get_conversation, self.key_builder.build(key))
        return row[0] if row else None

    async def set_data(self, key: StorageKey, data: dict):
        await asyncio.to_thread(
            db.set_conversation_data, self.key_builder.build(key), json.dumps(data)
        )

    async def get_data(self, key: StorageKey) -> dict:
        row = await asyncio.to_thread(db.get_conversation, self.key_builder.build(key))
        return json.loads(row[1]) if row else {}

    async def close(self):
        pass
