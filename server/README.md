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

### Project-associated control authoring

With `GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES=enabled`, Orbit's
feature-flag registry recognizing the flag, and Orbit authorization configured,
`PUT /api/v1/controls` accepts an optional `project_ids` list. Orbit must
authorize creation in every selected project. Omit the list to create an
organization control.

When the flag is missing, disabled, or absent from Orbit's synced flag registry,
project-scoped authoring, sharing, catalog eligibility, and runtime selection
stay disabled. Agent Control also requires Orbit's auth grant to report the flag
as enabled before using its project context.

For definition and metadata updates, Agent Control reads the full project list
from the stored control and asks Orbit to authorize the update in every project.
If the project list changes during authorization, the update returns HTTP 409.
Project sharing and stream binding writes use separate authorization checks.

Use `GET /api/v1/controls/{control_id}/projects` to load the current project list
and sharing version. Send the replacement list and `expected_version` to
`PUT /api/v1/controls/{control_id}/projects`. A stale version or a remaining
binding blocks removal, including a disabled binding. Existing bindings in
projects that stay on the list retain their settings.

For the stream catalog, call `GET /api/v1/controls` with
`eligible_for_target=true`, `attachment_target_type`, and
`attachment_target_id`. Orbit resolves the stream's project. Agent Control
filters to that project's shared controls and any readable organization
controls before pagination. Set `include_attachments=true` for binding state
on the selected stream.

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

A filter update replaces the previous mode. Binding reads return each
populated field, including an empty list.
The control's stages and step types still apply.

With the flag on, full definition updates must preserve the existing
`scope.step_names` and `scope.step_name_regex` values. Adding, removing, or
changing either value on an existing definition returns `400 VALIDATION_ERROR`.
This also applies to changes produced by rendering updated template inputs.
Use the stream binding to change the filter for a stream.

#### Attach, edit, and detach from Agent Stream → Controls

Use the Control Store catalog for available controls and the target-scoped
binding list for this stream's attachments. Join the results by `control_id`
and keep existing attached controls visible, including legacy clones.
The catalog returns definition-level `step_names` and `step_name_regex` when
present. Display the binding's filter first, including an empty list for any
step. Use the definition's filter only when both binding fields are absent.
An existing disabled binding appears off. When attaching it again, prefill
the filter picker from the control definition. For controls without a
binding, let users choose any step, exact names, or a regex.

1. On attach confirmation, send `PUT /api/v1/control-bindings/by-key` with the
   target pair, existing `control_id`, and chosen filter in the same request.
   This saves the active binding and filter together without cloning the
   control. A previously disabled binding stays inactive until confirmation,
   at which point the request reuses the row and saves the chosen filter.
2. To edit a filter on an attached control, send
   `PATCH /api/v1/control-bindings/by-key` with the same key and the new filter.
   Omit `enabled` to preserve the current state.
3. On detach confirmation, send `POST /api/v1/control-bindings/by-key:delete`
   with the same key. This removes that stream's binding and its filter.

With the flag on, writes that explicitly set a binding to `enabled: false`
return `400 VALIDATION_ERROR`. Existing disabled rows stay inactive until
explicitly attached or detached. With the flag off, writes to `enabled` retain
their legacy behavior.

When the flag is on, evaluation, agent initialization, and SDK refresh with a
target pair use only enabled bindings on that target. Without a target pair,
agent and policy associations are used. When the flag is off, targeted requests
use the legacy union of agent, policy, and target associations and honor only the
control definition's step name filter. Binding filters stay saved and take effect
again when the flag is re-enabled.

Apply the Agent Control migration before deploying the new readers. It adds
nullable columns and preserves existing binding IDs and uniqueness. A schema
downgrade removes saved filters, so use the feature flag to pause writes after
customers have saved them.
