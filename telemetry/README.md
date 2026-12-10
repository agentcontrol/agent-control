# Agent Control Telemetry

Shared telemetry contracts for Agent Control.

This package contains reusable telemetry abstractions shared across the
Agent Control SDK and server, including sync and async sink contracts and trace-context
helpers.

Trace-context providers return a dictionary with non-empty `trace_id` and
`span_id` strings, or `None` when there is no active span. Invalid provider
results are treated as missing trace context.
