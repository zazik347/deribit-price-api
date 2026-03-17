import aiohttp
from typing import Optional

class DeribitClient:
    BASE_URL = "https://www.deribit.com/api/v2/public"

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        """Поддержка async with"""
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Автоматическое закрытие сессии"""
        if self.session:
            await self.session.close()

    async def get_index_price(self, currency: str) -> Optional[float]:
        """
        Получает индексную цену с Deribit
        :param currency: 'BTC' или 'ETH'
        :return: цена как float или None при ошибке
        """
        url = f"{self.BASE_URL}/get_index_price"
        params = {"index_name": f"{currency.lower()}_usd"}

        try:
            async with self.session.get(url, params=params) as response:
                data = await response.json()
                if "result" in data and "index_price" in data["result"]:
                    return float(data["result"]["index_price"])
        except Exception as e:
            print(f"[Error] Failed to fetch {currency}_USD: {e}")
        return None
