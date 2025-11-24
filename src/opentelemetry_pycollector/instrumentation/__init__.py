"""OpenTelemetry instrumentation examples and utilities.

This package provides comprehensive examples of instrumenting various
Python libraries and frameworks with OpenTelemetry.
"""

from .jaeger_instrumentation import (
    JaegerInstrumentation,
    create_jaeger_instrumentation,
    instrument_function,
)

__all__ = [
    "JaegerInstrumentation",
    "create_jaeger_instrumentation",
    "instrument_function",
]
