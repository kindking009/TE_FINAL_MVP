import asyncio
import json
import aio_pika

RABBIT_URL = "amqp://guest:guest@localhost/"
QUEUE_NAME = "resume_processing_queue"

async def process_message(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body)
        print("📥 Job received:", data)

        # ----- HERE YOUR AI PROCESSING -----
        # call Gemini here
        await asyncio.sleep(3)

        print("✅ Analysis completed for:", data["application_id"])


async def main():
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue(QUEUE_NAME, durable=True)

    print("🚀 Worker started. Listening queue...")

    await queue.consume(process_message)
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
