import asyncio
import aio_pika
import json

async def main():
    connection = await aio_pika.connect_robust("amqp://guest:guest@localhost/")
    channel = await connection.channel()

    message = {
        "application_id": "123"
    }

    await channel.default_exchange.publish(
        aio_pika.Message(body=json.dumps(message).encode()),
        routing_key="resume_processing_queue"
    )

asyncio.run(main())
