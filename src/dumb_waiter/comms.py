import asyncio
import paho.mqtt.client as paho
from async_paho_mqtt_client import AsyncClient as amqtt

import logging
logger = logging.getLogger(__name__)

class CommsError(Exception):
    pass

class Comms:
    def __init__(self, connection_str: str, connection_timeout=None):
        self.MQTTS_BROKER = connection_str
        client = amqtt(
            host=self.MQTTS_BROKER,
            #port=self.MQTTS_PORT,
            #username=self.MQTTS_USERNAME,
            #password=self.MQTTS_PASSWORD,
            #client_id=self.MQTTS_ID,
            #tls=self.tls,
            #tls_insecure=self.tls_insecure,
            #keepalive=self.keepalive,
            #notify_birth=self.notify_birth,
        )
        self.client = client
        self.connection_timeout = connection_timeout

    @property
    def connected(self):
        return self.client.connected

    async def connect(self):
        await self.client.start()
        await self.client.wait_started(timeout=self.connection_timeout)


    async def send(self, topic: str, payload):
        if not self.connected:
            return

        result = await self.client.publish(topic, payload)

    def stop(self):
        self.client.stop()


    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *args, **kwargs):
        self.stop()
