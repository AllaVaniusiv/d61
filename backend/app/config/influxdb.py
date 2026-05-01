"""
InfluxDB configuration for IoT SaaS Platform

InfluxDB connection setup for time series data storage,
telemetry ingestion, and analytics.
"""

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from typing import Optional

from app.config.settings import get_settings

# InfluxDB client
settings = get_settings()
influx_client: Optional[InfluxDBClient] = None


def get_influx_client() -> InfluxDBClient:
    """
    Get InfluxDB client connection.
    
    Returns:
        InfluxDBClient: InfluxDB client instance
    """
    global influx_client
    
    if influx_client is None:
        influx_client = InfluxDBClient(
            url=settings.INFLUXDB_URL,
            token=settings.INFLUXDB_TOKEN,
            org=settings.INFLUXDB_ORG
        )
    
    return influx_client


def get_influx_write_api():
    """
    Get InfluxDB write API.
    
    Returns:
        Write API: InfluxDB write API instance
    """
    client = get_influx_client()
    return client.write_api(write_options=SYNCHRONOUS)


def get_influx_query_api():
    """
    Get InfluxDB query API.
    
    Returns:
        Query API: InfluxDB query API instance
    """
    client = get_influx_client()
    return client.query_api()


async def init_influxdb() -> None:
    """
    Initialize InfluxDB connection.
    """
    # Test connection
    client = get_influx_client()
    health = client.health()
    print(f"InfluxDB health: {health}")


async def close_influxdb() -> None:
    """
    Close InfluxDB connection.
    """
    global influx_client
    if influx_client:
        influx_client.close()
