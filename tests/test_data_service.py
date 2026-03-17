import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.data_service import DataService
from app.models.price import PriceRecord


@pytest.mark.asyncio
async def test_get_all_by_ticker():
    mock_session = AsyncMock(spec=AsyncSession)

    mock_records = [
        PriceRecord(ticker="BTC_USD", price=70000.0, timestamp=1773726450),
        PriceRecord(ticker="BTC_USD", price=70100.0, timestamp=1773726500),
    ]

    # Для get_all_by_ticker используется scalars().all()
    mock_execute_result = MagicMock()
    mock_execute_result.scalars.return_value.all.return_value = mock_records
    mock_session.execute = AsyncMock(return_value=mock_execute_result)

    service = DataService(mock_session)
    result = await service.get_all_by_ticker("BTC_USD")

    assert len(result) == 2
    assert result[0].price == 70000.0
    assert all(r.ticker == "BTC_USD" for r in result)


@pytest.mark.asyncio
async def test_get_latest_price():
    mock_session = AsyncMock(spec=AsyncSession)

    latest_record = PriceRecord(ticker="BTC_USD", price=70100.0, timestamp=1773726500)

    # Для get_latest_price используется scalar_one_or_none()
    mock_execute_result = MagicMock()
    mock_execute_result.scalar_one_or_none.return_value = latest_record
    mock_session.execute = AsyncMock(return_value=mock_execute_result)

    service = DataService(mock_session)
    result = await service.get_latest_price("BTC_USD")

    assert result is not None
    assert result.price == 70100.0
    assert result.ticker == "BTC_USD"


@pytest.mark.asyncio
async def test_get_latest_price_not_found():
    mock_session = AsyncMock(spec=AsyncSession)

    # scalar_one_or_none() возвращает None, если нет данных
    mock_execute_result = MagicMock()
    mock_execute_result.scalar_one_or_none.return_value = None
    mock_session.execute = AsyncMock(return_value=mock_execute_result)

    service = DataService(mock_session)
    result = await service.get_latest_price("BTC_USD")

    assert result is None
