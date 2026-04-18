# Flex tap

This project is an app, where you could log your workouts in gym. Right now, it has nothing, however, that is subject to change.

## How to run it

1. Create whatever virtual environment you want. This project has a .python-version file that says "flex-tap" to let [pyenv](https://github.com/pyenv/pyenv) know what environment to use, so the general recommendation is that you download that, create an env named `flex-tap`, and have zero problems.

2. Install the dependencies from requirements and requirements-dev files:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```
3. Go run [migrations](#migrations).

4. Then, to run a dev server, run the following in your terminal, while in the root of the project:

   ```bash
   fastapi dev main.py
   ```

Then you start working. Payment not included.

## Running tests

For now, this project simply uses the builting unittest library, which is plenty enough. Launch those using `python -m unittest`.

<h2 id="migrations">Running migrations</h2>

This application uses [Alembic](https://alembic.sqlalchemy.org/en/latest/) to manage migrations. It manages schema changes, and later might also take dumps to seed data as well.

### What one needs before running Alembic:

1. Go to the project root (that is `backend/..`, or in other words - the parent directory of the one where you found this file).
2. Create and populate a file named `.env` and populate it with relevant data. An empty example could be found in example.env in the same directory (unless you are blind).
3. Run `docker compose up -d` to launch the Postgres server.

Now it has a DB server to work with. Nice.

### How to operate Alembic

`alembic current` — shows which migration revision the database is currently on.\
`alembic heads` — shows latest available revision(s) in migration files.\
`alembic history` — lists migration timeline from oldest to newest.\
`alembic revision --autogenerate -m "SOME MESSAGE"` — creates a new migration by diffing models vs current DB schema.\
`alembic upgrade head` — applies all pending migrations to reach the latest schema.\
`alembic upgrade +1` — applies only the next migration.\
`alembic downgrade -1` — rolls back exactly one migration.\
`alembic downgrade base` — rolls back all migrations to an empty schema baseline.\
`alembic stamp head` — marks DB as up-to-date without running migration SQL.\
`alembic stamp base` — clears revision state without dropping tables.
