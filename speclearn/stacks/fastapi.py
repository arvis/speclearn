from speclearn.stacks.base import BaseStack, PhaseTemplate, StackError

_RULES = """\
# FastAPI Rules

## Build order (mandatory)
Models → Schemas → Services → Dependencies → Routes → Auth → Tests → Breaker

Never create route handlers before schemas exist.
Never put business logic in route handlers.
Never skip the service layer.

## SQLAlchemy 2.0
- Use `Mapped[T]` annotations, not Column(String)
- Async sessions only if you explicitly need async — default to sync
- Never call session methods outside of dependency scope

## Pydantic v2
- `model_config = ConfigDict(from_attributes=True)` for ORM models
- Separate request and response schemas — never share
- Use `Annotated[str, Field(min_length=1)]` not `str = ""` defaults

## Dependency injection
- DB session via `Depends(get_db)` — never import session directly
- Current user via `Depends(get_current_user)` on all protected routes
- Permissions as dependencies, not if-statements in route handlers

## Security
- `response_model=` on every route — controls what leaks in responses
- Never return ORM objects directly from routes
- Passwords hashed with passlib bcrypt — never md5, sha1, or plain
- JWT secret from environment variable — never hardcoded

## What Claude gets wrong in FastAPI
- Putting validation logic in routes instead of schemas
- Forgetting `response_model=` and leaking password hashes
- Using `db.query(Model)` (SQLAlchemy 1.x) instead of `select(Model)`
- Creating `async def` routes when sync is sufficient
- Importing models in schemas (circular import risk)
"""

_PHASES: list[PhaseTemplate] = [
    PhaseTemplate(
        number=1,
        name="SQLAlchemy Models & Migrations",
        description="Define database models with SQLAlchemy 2.0 and set up Alembic migrations.",
        tasks=[
            "Create SQLAlchemy base and engine setup",
            "Define ORM models using Mapped[T] annotations",
            "Initialise Alembic and create the first migration",
            "Verify migration runs cleanly against a test database",
        ],
        owasp_checks=[
            "A04 Insecure Design: no business logic in models",
            "Models contain only data structure — no HTTP knowledge",
        ],
        done_criteria=[
            "All models have Mapped[T] annotations (no Column(String))",
            "alembic upgrade head runs without errors",
            "No business logic in any model class",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_1.md and .speclearn/RULES.md. "
            "Create SQLAlchemy 2.0 models using Mapped[T]. "
            "Initialise Alembic and create the first migration. "
            "Do not add any business logic to models."
        ),
        learn_content="""\
## Why this phase order
Models come first because everything else depends on the database schema.
Schemas need models to know what fields to validate. Services need schemas
to know what operations are safe. Building routes first forces you to invent
a data shape on the fly, which always diverges from what the database needs.

## What breaks without this gate
Skipping models leads to schemas that don't match the database, services
that pass raw dicts instead of typed objects, and migrations written after
the fact to match broken code. The rework cost is high and invisible until
you hit a production data mismatch.

## Senior developer check
An experienced dev checks that every relationship is explicit (no implicit
backref), that nullable columns are intentional, and that no model method
contains a query — models are passive data containers.

## Context degradation signals
- Claude starts using Column(String) instead of Mapped[str]
- Claude adds helper methods to models that query the DB
- Claude skips __tablename__ or uses magic string column names
""",
    ),
    PhaseTemplate(
        number=2,
        name="Pydantic Schemas",
        description="Define request and response schemas with Pydantic v2.",
        tasks=[
            "Create request schemas for each resource",
            "Create response schemas separate from request schemas",
            "Add validators on all user-input fields",
            "Verify schemas serialize ORM objects via from_attributes",
        ],
        owasp_checks=[
            "A03 Injection: Pydantic validators on all user input fields",
            "Separate request/response schemas prevent over-posting",
        ],
        done_criteria=[
            "Every resource has distinct Create/Update/Response schemas",
            "All string fields have min_length or pattern constraints",
            "model_config = ConfigDict(from_attributes=True) on response schemas",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_2.md and .speclearn/RULES.md. "
            "Create Pydantic v2 schemas. Request and response schemas must be separate classes. "
            "All user-input string fields must have Annotated validators. "
            "Do not import ORM models into schema files."
        ),
        learn_content="""\
## Why this phase order
Schemas define the contract between HTTP and your service layer. Writing
them before services forces you to think about what data flows in and out
before you write logic that processes it. Writing them before routes prevents
route handlers from inventing ad-hoc validation.

## What breaks without this gate
Without schemas, validation ends up in route handlers as hand-rolled if
statements, or doesn't happen at all. Response schemas are what prevent
password hashes, internal IDs, and other sensitive fields from leaking into
API responses.

## Senior developer check
Checks that no schema imports from models (circular import risk), that
response schemas are not reused as request schemas (over-posting risk),
and that every field with user input has an explicit constraint.

## Context degradation signals
- Claude reuses the same schema for create and response
- Claude imports ORM models inside schema files
- Claude uses str instead of Annotated[str, Field(min_length=1)]
""",
    ),
    PhaseTemplate(
        number=3,
        name="Service Layer",
        description="Implement business logic in services, isolated from HTTP.",
        tasks=[
            "Create one service module per resource",
            "Services accept typed schema objects, return typed schema objects",
            "No HTTPException or Request objects in service code",
            "Unit-test service functions with mocked DB sessions",
        ],
        owasp_checks=[
            "A01 Broken Access Control: services don't bypass auth",
            "Services receive pre-validated data — never raw request bodies",
        ],
        done_criteria=[
            "No FastAPI imports in any service module",
            "Services receive schema objects, not dicts or ORM models",
            "All business rules are in services, not in route handlers",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_3.md and .speclearn/RULES.md. "
            "Implement the service layer. Services must not import from fastapi. "
            "They receive Pydantic schema objects and return Pydantic schema objects. "
            "No HTTP status codes or exceptions in services."
        ),
        learn_content="""\
## Why this phase order
Services are the business logic layer — they must exist before routes so
that routes become thin wiring, not logic-heavy handlers. Writing services
first makes them independently testable without spinning up an HTTP server.

## What breaks without this gate
Logic in route handlers cannot be unit-tested without mocking the entire
FastAPI request lifecycle. It also means the same logic gets duplicated
when you add a CLI command, a background task, or a second route.

## Senior developer check
Checks that services raise domain exceptions (not HTTPException), that they
don't read from request.headers, and that every operation is a pure function
of its input schema.

## Context degradation signals
- Claude imports HTTPException into service modules
- Claude starts passing Request objects to services
- Claude puts database queries in route handlers instead of services
""",
    ),
    PhaseTemplate(
        number=4,
        name="Dependencies",
        description="Wire auth and DB session as FastAPI dependencies.",
        tasks=[
            "Implement get_db dependency for session management",
            "Implement get_current_user dependency with JWT or session validation",
            "Add permission-check dependencies for protected resources",
            "Verify dependency injection works in unit tests with overrides",
        ],
        owasp_checks=[
            "A07 Auth Failures: dependency enforces auth on all protected routes",
            "DB session dependency ensures sessions are closed after each request",
        ],
        done_criteria=[
            "All protected routes use Depends(get_current_user)",
            "DB session never imported directly in route handlers",
            "Permission checks are dependencies, not if-statements",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_4.md and .speclearn/RULES.md. "
            "Implement FastAPI dependencies: get_db for DB sessions and "
            "get_current_user for auth. All protected routes must declare "
            "Depends(get_current_user). Permissions must be separate dependencies."
        ),
        learn_content="""\
## Why this phase order
Dependencies must exist before routes — a route that declares
Depends(get_current_user) will error at startup if the dependency doesn't
exist. Writing dependencies first also forces you to design the auth
interface before wiring it.

## What breaks without this gate
Without get_db as a dependency, sessions get created and left open,
causing connection pool exhaustion. Without get_current_user as a
dependency, developers paste auth logic into individual route handlers,
and some handlers inevitably get skipped.

## Senior developer check
Checks that get_db uses a try/finally or contextmanager to close the
session even on exception, and that get_current_user raises 401 (not 403)
for missing credentials.

## Context degradation signals
- Claude creates sessions inside route handlers with SessionLocal()
- Claude checks auth with if not current_user: raise HTTPException
- Claude forgets to yield in get_db and sessions never close
""",
    ),
    PhaseTemplate(
        number=5,
        name="Route Handlers",
        description="Wire routes to services via FastAPI routers.",
        tasks=[
            "Create APIRouter per resource",
            "Route handlers call services, not DB directly",
            "Every route declares response_model=",
            "Include all routers in the main FastAPI app",
        ],
        owasp_checks=[
            "A05 Misconfiguration: no debug routes, no unauthenticated admin endpoints",
            "response_model= on every route — no raw ORM leakage",
        ],
        done_criteria=[
            "All routes have response_model= declared",
            "No route handler contains database queries",
            "No unauthenticated route exposes admin or internal data",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_5.md and .speclearn/RULES.md. "
            "Create route handlers. Every route must declare response_model=. "
            "Handlers call services — no DB queries in handlers. "
            "No debug or unauthenticated admin endpoints."
        ),
        learn_content="""\
## Why this phase order
Routes are the last layer before the user. Writing them last means the
logic already exists in services and the contracts are already defined in
schemas — the route handler is just 3-5 lines of wiring.

## What breaks without this gate
Forgetting response_model= means ORM objects get serialised directly,
leaking every field including password hashes, internal IDs, and admin
flags. This is one of the most common FastAPI security mistakes.

## Senior developer check
Checks that every router has a prefix and tags= for OpenAPI grouping,
that status_code= is explicit on POST routes (201 not 200), and that
no route handler is longer than ~10 lines.

## Context degradation signals
- Claude returns ORM objects directly from routes
- Claude omits response_model= on some routes
- Claude puts validation or business logic inside route handlers
""",
    ),
    PhaseTemplate(
        number=6,
        name="Auth & Security Gate",
        description="Implement JWT auth, password hashing, and OWASP security checks.",
        tasks=[
            "Implement password hashing with passlib bcrypt",
            "Implement JWT creation and validation",
            "Load JWT secret from environment variable",
            "Run OWASP A02 check: verify no md5/sha1/plain passwords",
        ],
        owasp_checks=[
            "A02 Crypto Failures: bcrypt not md5, JWT secret from env not hardcoded",
            "Verify no plaintext passwords stored or logged",
        ],
        done_criteria=[
            "Passwords hashed with bcrypt (not md5 or sha1)",
            "JWT_SECRET loaded from environment, not hardcoded",
            "No password or token appears in any log output",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_6.md and .speclearn/RULES.md. "
            "Implement JWT auth and password hashing. Use passlib bcrypt. "
            "JWT secret must come from os.environ — never hardcode it. "
            "Verify no password or token is logged anywhere."
        ),
        learn_content="""\
## Why this phase order
Auth is implemented after routes exist because you need to know what you
are protecting before writing the protection. Implementing auth first
leads to over-engineering for routes that don't need it or under-protecting
routes that were added later.

## What breaks without this gate
A hardcoded JWT secret means every developer and every deployment shares
the same secret. A leaked secret allows anyone to forge tokens. Using md5
for passwords means a database dump exposes every user's password in seconds.

## Senior developer check
Checks that the JWT expiry is set (not infinite), that refresh tokens are
separate from access tokens if used, and that password comparison uses
bcrypt.verify (not ==).

## Context degradation signals
- Claude hardcodes SECRET_KEY = "secret" or "changeme"
- Claude uses hashlib.md5 or sha1 for password hashing
- Claude logs the JWT token or user password anywhere
""",
    ),
    PhaseTemplate(
        number=7,
        name="Integration Tests",
        description="Full request-response tests with mocked database.",
        tasks=[
            "Set up TestClient with dependency overrides",
            "Test success and error paths for each endpoint",
            "Verify 401 on protected endpoints without auth",
            "Verify response_model excludes sensitive fields",
        ],
        owasp_checks=[
            "A09 Logging Failures: logs don't contain passwords or tokens",
            "Test output must not print any credential values",
        ],
        done_criteria=[
            "All endpoints have at least one success test and one 4xx test",
            "Protected endpoints tested with and without valid token",
            "No password, token, or secret appears in test output",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_7.md and .speclearn/RULES.md. "
            "Write integration tests using FastAPI TestClient. "
            "Override DB and auth dependencies. "
            "Test every endpoint: success path and at least one error path. "
            "Confirm no credentials appear in test stdout."
        ),
        learn_content="""\
## Why this phase order
Integration tests come after all layers are wired because they test the
full stack — HTTP in, HTTP out. Writing them earlier would require stubbing
layers that don't exist yet, defeating the purpose.

## What breaks without this gate
Without integration tests, route handler bugs, missing response_model=
declarations, and broken auth dependencies are only discovered in production.
The cost of finding a security bug in production is orders of magnitude
higher than finding it in a test.

## Senior developer check
Checks that tests use app.dependency_overrides for DB and auth (not
monkeypatching), that at least one test verifies the 401 path, and that
no test asserts against raw ORM fields that should be hidden.

## Context degradation signals
- Claude patches internal functions instead of using dependency overrides
- Claude writes tests that only test the happy path
- Claude checks response.json()["password"] exists (leakage test backwards)
""",
    ),
    PhaseTemplate(
        number=8,
        name="Breaker Review",
        description="Claude checks its own output for antipatterns and OWASP violations.",
        tasks=[
            "Re-read all route handlers and verify response_model= present",
            "Re-check all OWASP gates from phases 1-7",
            "Verify no business logic leaked into route handlers",
            "Confirm no debug endpoints or hardcoded secrets remain",
        ],
        owasp_checks=[
            "All prior OWASP checks: A01-A09 re-verified",
            "A05 Misconfiguration: no debug=True in production config",
            "A02 Crypto: final audit of all password and token handling",
        ],
        done_criteria=[
            "All 7 prior OWASP gates re-confirmed clean",
            "No route handler longer than 15 lines",
            "No TODO or FIXME comments in production code",
        ],
        suggested_prompt=(
            "Read .speclearn/phases/phase_8.md and .speclearn/RULES.md. "
            "Review your own output. Check every route for response_model=. "
            "Re-verify all OWASP gates. Flag any antipatterns you introduced "
            "and fix them now before the project is marked complete."
        ),
        learn_content="""\
## Why this phase order
The breaker is last because it reviews the completed system. Reviewing
earlier means reviewing incomplete code — you'll miss issues in layers
that don't exist yet.

## What breaks without this gate
Context drift across a long session means Claude often contradicts its
own early decisions by phase 7. The breaker phase forces a cold re-read
of the full codebase, catching regressions that accumulated silently.

## Senior developer check
An experienced dev treats this as a mini code review: reads every file
end-to-end rather than checking items off a list. The goal is to catch
the things you stopped noticing because you wrote them.

## Context degradation signals
- Claude reports "all clear" without actually reading the files
- Claude flags issues but doesn't fix them, just documents them
- Claude adds new features during the review phase
""",
    ),
]


class FastAPIStack(BaseStack):
    name = "fastapi"
    phase_count = 8

    def get_rules(self) -> str:
        return _RULES

    def get_phases(self) -> list[PhaseTemplate]:
        return _PHASES

    def get_learn_content(self, phase_num: int) -> str:
        if phase_num < 1 or phase_num > self.phase_count:
            raise StackError(
                f"Invalid phase number: {phase_num}. Valid range is 1-{self.phase_count}."
            )
        return _PHASES[phase_num - 1].learn_content
