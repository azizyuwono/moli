"""Market data fetcher: Binance (crypto), yfinance (stocks), CoinGecko (fallback)."""

import logging
import os
from typing import Any

import pandas as pd
import requests

logger = logging.getLogger(__name__)

COINGECKO_BASE = "https://api.coingecko.com/api/v3"


class MarketData:
    def __init__(self, cache=None) -> None:
        self._cache = cache  # RedisCache instance, optional

        # Binance client (optional, needs API key)
        self._binance = None
        if os.getenv("BINANCE_API_KEY"):
            try:
                from binance.client import Client
                self._binance = Client(
                    os.getenv("BINANCE_API_KEY"),
                    os.getenv("BINANCE_API_SECRET"),
                    testnet=os.getenv("BINANCE_TESTNET", "true").lower() == "true",
                )
                logger.info("Binance client initialized (testnet=%s)", os.getenv("BINANCE_TESTNET"))
            except Exception as exc:
                logger.warning("Failed to init Binance client: %s", exc)

    def get_crypto_ohlcv(self, symbol: str, interval: str = "1h", limit: int = 100) -> pd.DataFrame:
        """Get OHLCV data for a crypto pair. Returns DataFrame."""
        cache_key = f"ohlcv:{symbol}:{interval}:{limit}"

        if self._cache:
            cached = self._cache.get(cache_key)
            if cached:
                return pd.DataFrame(cached)

        df = self._fetch_binance_ohlcv(symbol, interval, limit)
        if df.empty:
            df = self._fetch_coingecko_ohlcv(symbol)

        if not df.empty and self._cache:
            self._cache.set(cache_key, df.to_dict("records"), ttl_seconds=300)

        return df

    def _fetch_binance_ohlcv(self, symbol: str, interval: str, limit: int) -> pd.DataFrame:
        if not self._binance:
            return pd.DataFrame()
        try:
            # Normalize symbol: BTC -> BTCUSDT
            pair = symbol.upper()
            if not pair.endswith("USDT"):
                pair = f"{pair}USDT"

            klines = self._binance.get_klines(symbol=pair, interval=interval, limit=limit)
            df = pd.DataFrame(klines, columns=[
                "timestamp", "open", "high", "low", "close", "volume",
                "close_time", "quote_volume", "trades", "taker_buy_base",
                "taker_buy_quote", "ignore"
            ])
            for col in ["open", "high", "low", "close", "volume"]:
                df[col] = df[col].astype(float)
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            df.set_index("timestamp", inplace=True)
            return df[["open", "high", "low", "close", "volume"]]
        except Exception as exc:
            logger.warning("Binance OHLCV error for %s: %s", symbol, exc)
            return pd.DataFrame()

    def _fetch_coingecko_ohlcv(self, symbol: str) -> pd.DataFrame:
        """CoinGecko fallback — returns daily OHLCV for last 30 days."""
        coin_map = {"BTC": "bitcoin", "ETH": "ethereum", "SOL": "solana", "BNB": "binancecoin"}
        coin_id = coin_map.get(symbol.upper(), symbol.lower())
        try:
            resp = requests.get(
                f"{COINGECKO_BASE}/coins/{coin_id}/ohlc",
                params={"vs_currency": "usd", "days": "30"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            df = pd.DataFrame(data, columns=["timestamp", "open", "high", "low", "close"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            df.set_index("timestamp", inplace=True)
            df["volume"] = 0.0  # CoinGecko OHLC doesn't include volume
            return df
        except Exception as exc:
            logger.warning("CoinGecko OHLCV error for %s: %s", symbol, exc)
            return pd.DataFrame()

    def get_current_price(self, symbol: str) -> float | None:
        """Get current price for a crypto symbol."""
        cache_key = f"price:{symbol}"
        if self._cache:
            cached = self._cache.get(cache_key)
            if cached:
                return float(cached)

        price = self._get_binance_price(symbol) or self._get_coingecko_price(symbol)
        if price and self._cache:
            self._cache.set(cache_key, price, ttl_seconds=60)
        return price

    def _get_binance_price(self, symbol: str) -> float | None:
        if not self._binance:
            return None
        try:
            pair = symbol.upper()
            if not pair.endswith("USDT"):
                pair = f"{pair}USDT"
            ticker = self._binance.get_symbol_ticker(symbol=pair)
            return float(ticker["price"])
        except Exception:
            return None

    def _get_coingecko_price(self, symbol: str) -> float | None:
        coin_map = {"BTC": "bitcoin", "ETH": "ethereum", "SOL": "solana"}
        coin_id = coin_map.get(symbol.upper(), symbol.lower())
        try:
            resp = requests.get(
                f"{COINGECKO_BASE}/simple/price",
                params={"ids": coin_id, "vs_currencies": "usd"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get(coin_id, {}).get("usd")
        except Exception:
            return None

    def get_stock_data(self, ticker: str, period: str = "3mo") -> pd.DataFrame:
        """Get stock OHLCV via yfinance."""
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)
            return df[["Open", "High", "Low", "Close", "Volume"]].rename(
                columns=str.lower
            )
        except Exception as exc:
            logger.warning("yfinance error for %s: %s", ticker, exc)
            return pd.DataFrame()

    def get_market_summary(self) -> dict[str, Any]:
        """Get summary of major crypto markets."""
        symbols = ["BTC", "ETH", "SOL", "BNB"]
        summary = {}
        for sym in symbols:
            price = self.get_current_price(sym)
            if price:
                summary[sym] = {"price_usd": price}
        return summary
