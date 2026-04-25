# How Storage Classes Work

This project uses **storage classes** so routers and services do not talk to SQLAlchemy models directly.

If that sounds fancy, relax. It is just a wrapper around "open DB session, run query, return schema."

## The 10-second idea

- Models (`db/models.py`) = how rows are stored in the database.
- Schemas (`db/schemata.py`) = what Python code passes around.
- Storages (`db/storage/*_storage.py`) = translation layer between schemas and DB rows.

So instead of writing DB code in every router, we centralize it in one place.

## Why this exists

Because repeating DB code across routes is a mess:

- every route would open/close sessions itself
- every route would build SQLAlchemy queries itself
- every route would repeat "db model -> schema" conversion itself

Storages prevent that copy-paste soup.

## The base class (`BaseStorage`)

`BaseStorage` gives all storages two important things:

1. `db_builder` injection  
   You can pass a test database builder in tests, or use the default one in app code.

2. `_session(...)` context manager  
   - If no session is passed: it opens one and commits on success.  
   - If a session is passed: it reuses that session and does not auto-commit.  

That is how you can compose multiple storage calls inside one transaction when needed.

## What a normal storage does

A typical storage (like `UserStorage`) has methods:

- `create(schema)` -> inserts row, flushes, refreshes, returns schema
- `get(id)` -> returns one schema or `None`
- `get_all()` -> returns list of schemas
- `update(id, schema)` -> updates row and returns schema or `None`
- `delete(id)` -> returns `True`/`False`

Each method is intentionally boring. Boring is good. Boring means predictable.

## Flow example: `create(...)`

1. Receive schema object (for example `UserSchema`).
2. Build SQLAlchemy model object (for example `User`).
3. Add it to session.
4. `flush()` so DB assigns generated fields (id/timestamps).
5. `refresh()` so in-memory object has DB values.
6. Convert DB model back to schema.
7. Return schema to caller.

That is the same pattern repeated across most storages.

## Why convert DB models to schemas?

Because returning raw ORM objects everywhere leaks persistence details into the whole app.

Schemas are cleaner boundaries:

- easier to validate
- easier to test
- less accidental lazy-loading surprises
- easier to change internals later

## Session ownership rule (important)

When you call a storage method with no `session`, the storage owns the transaction.

When you pass a `session`, **you** own the transaction.

In plain terms: whoever opened the transaction is responsible for finishing it.

## How upcoming auth storages fit this

`AuthCredentialStorage` and `RefreshTokenStorage` should follow the same pattern:

- accept optional session
- do simple, explicit queries
- return schema-shaped data (or model_validate outputs if that remains project style)
- avoid hidden side effects

For refresh-token rotation, you can pass one shared session so:

- old token is marked revoked
- new token row is inserted
- both changes commit together

One transaction, one consistent result.

## Short version

Storage classes are the app's DB adapter layer:

- routers/services ask storage for data
- storage talks to SQLAlchemy
- storage returns schemas
- session handling is consistent

Not glamorous. Very useful. Exactly what you want.
