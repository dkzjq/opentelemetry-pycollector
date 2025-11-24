"""
OpenTelemetry Python Collector Examples

A comprehensive example project demonstrating OpenTelemetry tracing capabilities
in Python with various instrumentation patterns.
"""

__version__ = "0.1.0"
__author__ = "OpenTelemetry Collector Examples"
__email__ = "examples@opentelemetry.io"

from .config import setup_telemetry
from .examples import (
    basic_tracing_example,
    nested_spans_example,
    run_instrumentation_example,
    run_span_attributes_example,
    run_nested_span_attributes_example,
)

__all__ = [
    "setup_telemetry",
    "basic_tracing_example",
    "nested_spans_example", 
    "run_instrumentation_example",
    "run_span_attributes_example",
    "run_nested_span_attributes_example",
]
