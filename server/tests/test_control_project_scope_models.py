"""Database compatibility and isolation for project-associated controls."""

from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError

from agent_control_server.models import Control, controls_projects


def test_org_control_defaults_to_global(db_engine: Engine) -> None:
    with db_engine.connect() as conn:
        is_global = conn.execute(
            Control.__table__.insert()
            .values(namespace_key="scope-test", name="legacy-control")
            .returning(Control.is_global)
        ).scalar_one()

        assert is_global is True


def test_control_project_links_are_unique_and_namespace_scoped(db_engine: Engine) -> None:
    namespace = "scope-test"
    with db_engine.connect() as conn:
        control_id = conn.execute(
            Control.__table__.insert()
            .values(namespace_key=namespace, name="shared-control", is_global=False)
            .returning(Control.id)
        ).scalar_one()
        projects = [uuid4(), uuid4()]
        for project_id in projects:
            conn.execute(
                controls_projects.insert().values(
                    namespace_key=namespace, control_id=control_id, project_id=project_id
                )
            )
        for invalid_namespace in (namespace, "other-scope"):
            with pytest.raises(IntegrityError), conn.begin_nested():
                conn.execute(
                    controls_projects.insert().values(
                        namespace_key=invalid_namespace,
                        control_id=control_id,
                        project_id=projects[0],
                    )
                )
        conn.execute(Control.__table__.delete().where(Control.id == control_id))
        remaining_projects = conn.execute(
            select(controls_projects.c.project_id).where(
                controls_projects.c.namespace_key == namespace,
                controls_projects.c.control_id == control_id,
            )
        ).all()
        assert remaining_projects == []
