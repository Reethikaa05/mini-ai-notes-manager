This project uses SQLAlchemy and creates tables with `Base.metadata.create_all(...)` for simplicity.

If you prefer migrations, you can use Alembic:

1. pip install alembic
2. alembic init alembic
3. configure `alembic.ini` to use sqlite:///./notes.db
4. create migration script and run `alembic upgrade head`

For the assessment, create_all is acceptable; mention migration readiness in README/notes.md.
