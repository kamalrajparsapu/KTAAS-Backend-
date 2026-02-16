import asyncio
import redis.asyncio as aioredis
import json
from fastapi import WebSocket
import redis

class RedisPubSubManager:
    """
        Initializes the RedisPubSubManager.

    Args:
        host (str): Redis server host.
        port (int): Redis server port.
    """

    def __init__(self, host='localhost', port=6379):
        self.redis_host = host
        self.redis_port = port
        self.pubsub = None
        self.sync_conn = None

    async def _get_redis_connection(self) -> aioredis.Redis:
        """
        Establishes a connection to Redis.

        Returns:
            aioredis.Redis: Redis connection object.
        """
        return aioredis.Redis(host=self.redis_host,
                              port=self.redis_port,
                              auto_close_connection_pool=False)

    def get_redis_sync_connection(self):
        return redis.Redis(host=self.redis_host,
                              port=self.redis_port,
                              db=0)

    def get_chat_history(self, room_id):
        r = self.sync_conn
        # Retrieve the history  
        messages = r.lrange(room_id, 0, -1)  
        response_list = []
        for message in messages:  
            response_list.append(json.loads(message.decode('utf-8')))
        return response_list

    def get_existing_connections_ids(self, user_name, use_case_name):
        session_ids = []
        r = self.sync_conn
        for key in r.scan_iter():
            key = str(key)
            if user_name in key and use_case_name in key:
                sess_id = eval(key.split("_")[-2])
                if type(sess_id) == int:
                    session_ids.append(sess_id)
        session_ids.reverse()
        return session_ids

    def clear_history(self, room_id):
        r = self.sync_conn
        r.ltrim(room_id, 1, 0)

    def push_chat_history(self, room_id, response_dict):
        r = self.sync_conn
        r.rpush(room_id, json.dumps(response_dict))

    async def connect(self) -> None:
        """
        Connects to the Redis server and initializes the pubsub client.
        """
        self.redis_connection = await self._get_redis_connection()
        self.pubsub = self.redis_connection.pubsub()
        self.sync_conn = self.get_redis_sync_connection()

    async def _publish(self, room_id: str, message: str) -> None:
        """
        Publishes a message to a specific Redis channel.

        Args:
            room_id (str): Channel or room ID.
            message (str): Message to be published.
        """
        await self.redis_connection.publish(room_id, message)

    async def subscribe(self, room_id: str) -> aioredis.Redis:
        """
        Subscribes to a Redis channel.

        Args:
            room_id (str): Channel or room ID to subscribe to.

        Returns:
            aioredis.ChannelSubscribe: PubSub object for the subscribed channel.
        """
        await self.pubsub.subscribe(room_id)
        return self.pubsub

    async def unsubscribe(self, room_id: str) -> None:
        """
        Unsubscribes from a Redis channel.

        Args:
            room_id (str): Channel or room ID to unsubscribe from.
        """
        await self.pubsub.unsubscribe(room_id)