# Agent Control Models

Shared Pydantic models used by the server and SDKs. These models define the API contract for agents, controls, evaluation requests, and responses.

## What this package provides

- Strongly typed request/response schemas
- Consistent validation and serialization across server and SDKs
- A single source of truth for model changes

## JSON Schema compatibility

Custom evaluator config schemas support ordinary schemas and in-document `#`
references. External HTTP, HTTPS, file, and relative document references are no
longer supported and are rejected at registration and validation. Migrate such
references to in-document definitions. Literal data under `const`, `enum`,
`default`, and `examples` may still contain `$ref`-looking keys.

Public schema-validation errors are intentionally generic: they do not expose
schema contents, instance values, or referenced URLs.

The same reference contract applies to registered evaluators' `config_schema`
and the builtin JSON evaluator's `json_schema` configuration. These schemas are
rejected without network or filesystem retrieval:

| Reference | Rejected schema |
| --- | --- |
| HTTPS | `{"$ref": "https://example.com/schema.json"}` |
| File | `{"$ref": "file:///tmp/schema.json"}` |
| Relative document | `{"$ref": "schemas/common.json"}` |

This in-document reference is accepted and validates `{"user_id": "user-42"}`:

```json
{
  "$defs": {"user_id": {"type": "string"}},
  "type": "object",
  "properties": {"user_id": {"$ref": "#/$defs/user_id"}}
}
```

## Usage

```python
from agent_control_models import Agent, Step

agent = Agent(agent_name="support-bot", agent_description="Support agent")
step = Step(type="llm", name="chat", input="hello")
```

## Control execution duration

Evaluation responses include an optional top-level `execution_duration_ms` on each
`ControlMatch` in `matches`, `non_matches`, and `errors`. It measures that control's
condition evaluation in wall-clock milliseconds, including the visited condition
leaves, evaluator work, and time waiting for an evaluator concurrency slot.
Control loading and request/response overhead are outside this measurement.

Completed evaluations include a nonnegative value, including evaluator failures.
Precheck failures have no duration, and canceled evaluations produce no result.
Older responses without the field remain valid. The Python SDK copies the value
to `ControlExecutionEvent.execution_duration_ms`; the TypeScript SDK exposes it as
`executionDurationMs`.

## Tests

```bash
cd models
uv run pytest
```

Full guide: https://docs.agentcontrol.dev/components/models
