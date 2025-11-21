"""Configuration module for OpenTelemetry setup."""

from .telemetry import setup_telemetry, get_tracer, shutdown_telemetry

__all__ = ["setup_telemetry", "get_tracer", "shutdown_telemetry"]
