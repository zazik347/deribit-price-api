from sqlalchemy import Column, Integer, String, Float, BigInteger
from sqlalchemy.ext.declarative import declarative_base

# Базовый класс для всех моделей
Base = declarative_base()

class PriceRecord(Base):
    """
    Модель для хранения индексных цен с Deribit.
    """
    __tablename__ = "price_records"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(10), nullable=False)  # 'BTC_USD', 'ETH_USD'
    price = Column(Float, nullable=False)        # Цена
    timestamp = Column(BigInteger, nullable=False)  # Unix time (в секундах)

    def __repr__(self):
        return f"<PriceRecord(ticker={self.ticker}, price={self.price}, timestamp={self.timestamp})>"
