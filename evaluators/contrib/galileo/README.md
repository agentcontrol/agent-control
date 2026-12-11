# Galileo Luna Evaluator

Integration package for Galileo Luna evaluator.

## Migrating from Luna2

The `galileo.luna2` evaluator ID has been removed. Existing controls that use
`galileo.luna2` should migrate to `galileo.luna` and update their evaluator
configuration to use the direct Luna scorer fields. `scorer_id` is required;
`scorer_label` is optional.

For temporary Assistant draft compatibility, `scorer_version_id` may be omitted
or null in all three evaluator configurations: `galileo.luna`, `galileo.llm`,
and `galileo.decision_models`. UI authoring already populates scorer versions.
A supplied version must be non-empty, and executing callers must populate a
resolved scorer version before evaluation. Execution without
a resolved version returns an explicit local error before any HTTP request;
Agent Control never chooses a default version. Stricter authoring and caller
resolution requirements will be handled in a follow-up change.

The evaluator always sends a structured scorer-invoke request containing a
serialized Galileo Core record, the scorer version, and authenticated execution
context from runtime extensions. Missing required context or an unsupported
step type returns an explicit validation error before sending a request.

The evaluator calls the URL configured by `GALILEO_LUNA_INVOKE_URL`; the target
must support the structured scorer invoke contract and internal Galileo secret
auth. Set `threshold` and `operator` as needed. If you still need the legacy
Luna2 evaluator, pin `agent-control-evaluator-galileo <8`.

`galileo.llm` and `galileo.decision_models` also use structured requests.
Their availability remains controlled by `GALILEO_FEATURE_FLAG_LLM_EVALUATOR`
and `GALILEO_FEATURE_FLAG_DECISION_MODELS_EVALUATOR`, respectively. Set the
corresponding flag to `enabled` to expose either evaluator.

The optional evaluator `config` mirrors Orbit's allowlisted scorer-invoke
configuration. Supported keys are `threshold`, `score_threshold`, and
`request_timeout_seconds`; unsupported keys are rejected locally before an HTTP
request is made.

Agent Control always sends an Orbit execution timeout shorter than its HTTP
deadline. When `request_timeout_seconds` is omitted, it defaults to 80% of the
configured HTTP timeout (8 seconds for the default 10-second deadline).

## Install

Canonical install path:

```bash
pip install "agent-control-evaluators[galileo]"
```

Grandfathered convenience aliases remain available:

```bash
pip install "agent-control-sdk[galileo]"
```

Fallback direct wheel install:

```bash
pip install agent-control-evaluator-galileo
```

See full documentation in: https://docs.agentcontrol.dev/concepts/evaluators/contributing-evaluator

Example with usage: https://docs.agentcontrol.dev/examples/galileo-luna
