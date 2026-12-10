# Agent Control Server

FastAPI server that powers Agent Control. It manages agents and controls, evaluates requests at runtime, and exposes REST APIs used by the SDKs and UI.

## What it provides

- Agent registration and control association
- Control CRUD and evaluator configuration
- Runtime evaluation (`/api/v1/evaluation`) with pre/post stages
- Observability endpoints for events and stats
- API key authentication for production deployments

## Quick start (local)

From the repo root:

```bash
make sync
make server-run
```

Server runs on http://localhost:8000. The UI expects this base URL by default.

To use non-default local ports with `make server-run`, export
`AGENT_CONTROL_PORT` for the server listen port. If you also want the local
Postgres container exposed on a different host port, set
`AGENT_CONTROL_DB_HOST_PORT` and point the server at the same value with
`AGENT_CONTROL_DB_PORT`.

## Database migrations

The server package includes the `agent-control-migrate` command for bundled
Alembic migrations.

In production, migrations are serialized with a Postgres advisory lock. Alembic
runs each migration revision in its own transaction, so if an upgrade across
multiple revisions fails, earlier revisions may already be committed. Check the
current revision before retrying:

```bash
agent-control-migrate current
agent-control-migrate upgrade head
```

## PostgreSQL driver runtime

`agent-control-server` depends on plain `psycopg`. The published Docker image
installs Debian `libpq5` and sets `PSYCOPG_IMPL=python` so the server uses
psycopg's Python implementation with the OS libpq library.

For wheel-based deployments outside Docker, either install the OS libpq runtime
package for your platform, or install `agent-control-server[binary]` if you want
psycopg's bundled binary package.

## Configuration

Server configuration is driven by environment variables (database, auth, observability, evaluators). For the full list and examples, see the docs.

Full guide: https://docs.agentcontrol.dev/components/server

### Binding lists with Orbit authorization

When `AGENT_CONTROL_AUTH_UPSTREAM_URL` points to Orbit's
`/internal/auth/agent_control/check_management_access` route, binding lists need
both `target_type` and `target_id`:

```http
GET /api/v1/control-bindings?target_type=log_stream&target_id=<log-stream-uuid>&limit=100
```

Add `control_id` to filter bindings within that target. Include both target
parameters on every pagination request. A missing, blank, or incomplete target
returns `422 VALIDATION_ERROR` before calling the authorization service.

This requirement follows Orbit's target-scoped authorization contract. Local
authentication and generic HTTP upstreams keep their namespace-wide list behavior.
Unexpected upstream rejections still return `502 AUTH_UPSTREAM_REJECTED`.

### Stream binding step-name filters

Set `GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES=enabled` on the Agent Control
deployment to allow binding create and update requests to supply one step-name
filter. The flag defaults to off. The clone-and-bind endpoint accepts the same
fields in `target_binding`. These writes use the destination stream's existing
binding permission.

| Input | Effect |
| --- | --- |
| Omit both fields | Keep the existing filter on update, or inherit on create |
| Set both fields to `null` | Inherit the control definition's filter |
| Set `step_names` to `[]` | Match any step name |
| Set `step_names` to a list of names | Match the listed names exactly |
| Set `step_name_regex` | Match the validated RE2 pattern |

A filter update replaces the previous mode. A toggle-only PATCH leaves it
intact. Binding reads return each populated field, including an empty list.
The control's stages and step types still apply.

When the flag is on, evaluation, agent initialization, and SDK refresh with a
target pair use only enabled bindings on that target. Without a target pair,
agent and policy associations are used. When the flag is off, targeted requests
use the legacy union of agent, policy, and target associations. Saved filters
still apply to resolved controls with a binding on the requested target.

Apply the Agent Control migration before deploying the new readers. It adds
nullable columns and preserves existing binding IDs and uniqueness. A schema
downgrade removes saved filters, so use the feature flag to pause writes after
customers have saved them.
