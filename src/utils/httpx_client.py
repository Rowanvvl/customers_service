"""
    远程调用
"""
import asyncio
from httpx import AsyncClient

http_client: AsyncClient | None = None

def init_http_client():
    global http_client
    http_client = AsyncClient(timeout=10.0)


async def close_http_client():
    await http_client.aclose()

async def test():
    init_http_client()
    result = await http_client.get('http://0.0.0.0:18081/orders/20260408002/logistics')
    print(result.json())
if __name__ == '__main__':
    asyncio.run(test())
