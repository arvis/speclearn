# speclearn — Teaching Curriculum & Gap Analysis
# What we teach, what's missing, what order it goes in

---

## Guard Skip Warning System

### When guard is skipped — three warning levels

**Level 1 — Soft warning (fun/learning intent, first run)**
```
⚠ You skipped speclearn guard.

This means Claude Code has unrestricted access to:
  - Your entire filesystem
  - Git (including force push)
  - Any database connection in your .env
  - External APIs with real credentials

For a learning project this may be fine.
Type ACCEPT to continue without gates, or run:
  speclearn guard
```

**Level 2 — Hard warning (portfolio/product intent)**
```
⛔ speclearn guard has not been run.

For a Product project this is not recommended.
Real incidents that happened without gates:
  - Repo wiped by overnight agentic session
  - Production database migrated incorrectly
  - Real payment API called during testing

You can continue but you accept full responsibility
for any data loss or irreversible actions.

Type: I UNDERSTAND THE RISKS to continue anyway
Or run: speclearn guard (5 minutes)
```

**Level 3 — Recurring warning (every session without guard)**
```
Every time speclearn is run without guard having been
completed, the warning repeats. It never silences.
It can be dismissed per-session but not permanently
disabled for product intent projects.
```

### Warning injected into PLAN.md if guard skipped
```markdown
⚠ WARNING: speclearn guard was not completed for this 
project. Claude Code has unrestricted permissions.
Run `speclearn guard` before starting agentic sessions.
```

This makes the warning visible to any teammate who
opens the spec, not just the person who skipped it.

---

## Full Teaching Curriculum — What We Have

### ✅ COVERED — Research & Planning

**Why research before building**
- Researcher role: competitive landscape, existing solutions
- "Not invented here" syndrome is expensive
- Teaches: validate the idea before investing in it

**Why plan before coding**
- PM role: scope, success criteria, what you're NOT building
- Devil's Advocate: assumptions, failure modes
- Teaches: the most expensive bugs are wrong requirements

**Multiple roles methodology**
- 5 roles for product, fewer for other intents
- Sequential gate system — cannot skip
- Teaches: different stakeholders ask different questions
- Teaches: defending your idea makes it stronger or kills it early

**Intent-aware planning**
- Product vs learning vs portfolio vs fun
- Different roles, different tone, different depth
- Portfolio genericness detection and warning
- Teaches: professional judgment about what a project needs

### ✅ COVERED — Safety & Guards

**Filesystem gates**
- Deny list for destructive operations
- Protected paths (migrations, .env)
- Teaches: agents need structural constraints, not just trust

**Git gates**
- No force push, no rebase, no --no-verify
- speclearn controls commits at phase boundaries
- Teaches: version control is your safety net — protect it

**Database gates**
- Claude generates migrations, humans apply them
- No DROP, no truncate, no direct schema changes
- Teaches: irreversible operations need human in the loop

**External service gates**
- Environment file structure (.env.local, .env.test)
- Production credentials never on local machine
- Teaches: credential hygiene as a habit, not an afterthought

**Guard skip warnings**
- Soft/hard warning levels by intent
- Recurring — never permanently silenced for product
- Injected into PLAN.md for team visibility

### ✅ COVERED — Spec & Phase Discipline

**Spec-first methodology**
- PLAN.md, RULES.md generated before code
- Phase ordering enforced (models → schemas → services → routes)
- Teaches: structure before implementation

**Phase gates**
- speclearn next checks OWASP per phase before advancing
- Cannot skip phases
- Teaches: done means verified, not just written

**Commit discipline**
- Commit after every phase, controlled by speclearn
- Natural rollback points
- Teaches: git history as project narrative

**Tests first, unhappy path first**
- Enforced at phase level
- Teaches: tests are design tools, not afterthoughts

### ✅ COVERED — Stack-Specific Best Practices

**Django/DRF rules**
- Build order, N+1 detection, antipatterns
- OWASP per phase

**FastAPI rules**
- Pydantic v2, SQLAlchemy 2.0, sync-first
- Dependency injection, response_model as security
- Django→FastAPI mental model mapping

### ✅ COVERED — Security

**OWASP Top 10 per phase**
- Not just a final checklist — woven into every phase
- Teaches: security is a phase-by-phase discipline

**Password policy**
- Minimum requirements, common password rejection
- Teaches: defaults are insufficient

**Credential hygiene**
- .env structure, gitignore, no production credentials locally

### ✅ COVERED — AI Tool Economics

**Token efficiency**
- Estimator before generation
- --lean mode
- Per-phase context guidance
- Teaches: focused context beats large context

**speclearn context command**
- Exact files to include per phase
- Teaches: Claude works better with less, not more

---

## Gap Analysis — What's Missing

### ❌ GAP 1 — Git Habits as AI Safety (Intent-Aware)

We cover git gates (no force push, no rebase) but not
the AI-specific git habits that matter most. Branching
is NOT the primary lesson for solo developers — it adds
friction without proportional benefit when working alone.

**The real solo developer horror story:**
Not "I pushed to main." It's "I can't find where things
went wrong because my history is 50 agent commits all
saying 'updated files'."

**What to teach by intent:**

Solo / fun / learning:
- Commit before every agentic session (clean rollback point)
- Read git diff before accepting agent work
- git stash as a quick safety net
- Meaningful commit messages — agent work is hard to audit

Portfolio:
- One branch per feature — employers read git history
- Meaningful commits are part of the portfolio signal
- Clean history shows professional habits

Product / team:
- Feature branch per phase
- PR review before merge even solo
- Main branch protection

**Delivered as:** Guard Gate 5, intent-aware messaging.
speclearn checks clean working tree before every
speclearn next or speclearn check call.

**LEARN.md teaching moment:**
```
Git history is your AI session audit trail.

When something goes wrong — and eventually it will —
git history is how you find where. An agent committing
50 times with vague messages is an agent you cannot audit.

Read the diff before accepting agent work.
Not because Claude is usually wrong.
Because the one time it is wrong,
you want to catch it before it's committed.
```

---

### ❌ GAP 2 — Context Window Management as a Skill

We cover token cost but not context window as a
quality control mechanism. These are related but different.

**What's missing:**
- When to start a new Claude session vs continue
- Signs that Claude is losing context (repeating itself,
  contradicting earlier decisions, forgetting rules)
- How to reset context without losing project state
- CLAUDE.md as persistent context across sessions
- What to put in CLAUDE.md vs what to include per-session

**Why it matters:**
Context degradation is invisible. Claude doesn't say
"I've forgotten your RULES.md." It just starts making
mistakes that match a fresh session with no rules.
Developers blame Claude when the real issue is context.

**Teaching moment:**
```
Signs your Claude session has lost context:
- Suggests pip instead of uv
- Writes a ViewSet before a serializer exists
- Ignores a rule you set 20 messages ago
- Produces code that contradicts Phase 1 decisions

Action: start fresh session, re-anchor with CLAUDE.md
and current phase file only. Don't paste everything.
```

---

### ❌ GAP 3 — Prompt Quality as a Learnable Skill

speclearn generates the spec but the developer still
writes prompts during development. Bad prompts produce
bad code even with a perfect spec.

**What's missing:**
- What makes a good phase-level prompt
- How to reference the spec in prompts
- When to be prescriptive vs when to let Claude decide
- How to correct Claude without starting over
- The difference between "fix this" and a useful correction

**Teaching moment per phase:**
Each phase task file should include a suggested
opening prompt — not to copy blindly, but to show
what a well-formed prompt looks like for that task.

```markdown
## Suggested opening prompt for Phase 2

"Following the spec in .speclearn/phases/phase_2_schemas.md,
create the Pydantic schemas for the User resource.
Start with the unhappy path tests. Do not create any
route handlers yet — schemas only."

Why this works:
- References the spec explicitly
- States what NOT to do (prevents phase bleeding)
- Leads with tests (enforces your rule)
- Scoped to one resource (focused context)
```

---

### ❌ GAP 4 — Context Window Management

We cover token cost but not context degradation —
a different and more insidious problem. Claude doesn't
announce when it's forgotten your rules. It just starts
making mistakes developers blame on Claude quality,
when the real issue is context management.

**Three things to teach:**

**1. Recognising context degradation**
Signs your session needs a reset:
- Suggests pip or virtualenv instead of uv
- Contradicts Phase 1 decisions made earlier
- Ignores rules from RULES.md it was following before
- Adds async def without documented reason
- Gives shorter, vaguer responses than session start
- Forgets phase boundary and jumps ahead

When you see these: don't keep pushing.
Start fresh and re-anchor properly.

**2. Minimal re-anchor — not pasting everything**
Common mistake after degradation: paste entire project back.
Burns tokens, refills window with the same noise.
Surgical approach — three files maximum:
- RULES.md (constraints)
- Current phase file (current task)
- One relevant source file (current state)

`speclearn context` generates this list automatically.

**3. /compact as a proactive habit**
Claude Code's /compact summarises conversation history
to free context space. Most developers don't know it exists.
Teach it as proactive hygiene, not emergency measure:
- After completing a major task within a phase
- When responses feel shorter or vagier
- Before starting a new task in same session
- Every ~30-40 messages as general rule

**Delivered as:**
- LEARN.md for every phase (degradation signals section)
- speclearn context output (re-anchor prompt + compact reminder)

```bash
$ speclearn context --phase 2

Include these files:
  .speclearn/RULES.md
  .speclearn/phases/phase_2_schemas.md
  app/models/user.py

Re-anchor prompt for new session:
  "Read RULES.md and phase_2_schemas.md.
   Phase 2 only. Schemas, no routes yet."

Session feeling inconsistent? Run /compact then re-anchor.
Estimated tokens: ~1,200
```

---

### ❌ GAP 5 — Debugging AI-Generated Code

Claude produces plausible-looking code that can be
subtly wrong in ways that are hard to spot.

**What's missing:**
- How to read AI-generated code critically
- Common patterns where code looks right but isn't
  (especially around auth, permissions, edge cases)
- How to test beyond the happy path Claude wrote
- When to rewrite vs when to fix Claude's output
- Recognising when Claude is "hallucinating" an API

**Teaching moment:**
```
The three questions for every Claude-generated function:

1. Does this handle the case where input is None/empty?
   (Claude almost always forgets this)

2. Does this fail safely or silently?
   (Silent failures are the hardest bugs to find)

3. If this function were called by a malicious user,
   what could they make it do?
   (Claude optimises for happy path, not adversarial input)
```

---

### ❌ GAP 6 — Dependency & Supply Chain Awareness

We enforce uv and pinned dependencies but we don't
teach WHY as a security lesson.

**What's missing:**
- What a supply chain attack looks like
- Why lockfiles matter (not just for reproducibility)
- How to evaluate a new dependency before adding it
- `uv audit` as a habit, not a one-time check
- The "do I really need this package?" question

**Teaching moment:**
```
Before adding any dependency, ask:
1. How many weekly downloads? (popularity = scrutiny)
2. When was it last updated?
3. Who maintains it? (single person = bus factor risk)
4. What does it actually do? Could stdlib do this?
5. Has it had security advisories? (check uv audit)

Claude will suggest packages confidently.
It does not evaluate supply chain risk.
That's your job.
```

---

### ❌ GAP 7 — Documentation as a First-Class Output

We generate specs and LEARN.md but we don't teach
documentation discipline during development.

**What's missing:**
- Docstrings as Claude context (Claude reads them)
- README as a living document, updated per phase
- ADR (Architecture Decision Records) for key decisions
- How good documentation makes future AI sessions better

**Why it matters for AI specifically:**
Good docstrings are free Claude context. A well-documented
function tells Claude what it does without Claude having
to infer from implementation. This reduces hallucination
and improves suggestion quality.

**Teaching moment:**
```
Write docstrings for Claude, not just humans.

# Bad — Claude has to infer intent from implementation
def calculate_discount(user, order):
    if user.tier == 'premium' and order.total > 100:
        return order.total * 0.15
    return 0

# Good — Claude knows intent, constraints, edge cases
def calculate_discount(user: User, order: Order) -> Decimal:
    """
    Calculate discount amount for an order.
    
    Premium users get 15% off orders over €100.
    Returns 0 for all other cases.
    Does not apply to already-discounted items.
    """
```

---

## Teaching Priority Order

Based on gap analysis, here's what to add to speclearn
and in what order of importance:

```
Priority 1 — Must have at MVP
  Gap 1: Branching strategy before agentic work
  Gap 4: Agentic session management (15-minute rule)
  → These directly prevent the horror stories

Priority 2 — Add in Phase 2
  Gap 2: Context window management
  Gap 3: Prompt quality per phase task file
  → These improve quality of what gets built

Priority 3 — Add in Phase 3
  Gap 5: Debugging AI-generated code
  Gap 6: Dependency & supply chain awareness
  Gap 7: Documentation as Claude context
  → These make developers genuinely better long-term
```

---

## Complete Teaching Map

When speclearn is fully built, a developer who uses it
from guard → plan → init → through all phases will
have been taught:

**Before touching code:**
- Research before building (Researcher role)
- Plan and scope clearly (PM role)
- Challenge your own assumptions (Devil's Advocate)
- Think technically before coding (Architect role)
- Design security in (Security Reviewer role)
- Set agent boundaries (guard)
- Branch before agent work (Gap 1 addition)

**During development:**
- Phase discipline — right order, right gates
- Tests first, unhappy path first
- Commit at phase boundaries
- Context window hygiene (Gap 2 addition)
- Prompt quality (Gap 3 addition)
- Agent session management (Gap 4 addition)
- Dependency evaluation (Gap 6 addition)

**Code quality:**
- Stack-specific antipatterns (Django/FastAPI rules)
- N+1 detection
- OWASP per phase
- Password policy
- Credential hygiene

**Review & debugging:**
- Breaker agent methodology
- Debugging AI-generated code critically (Gap 5 addition)
- Documentation as Claude context (Gap 7 addition)

---

## What speclearn teaches that no other tool does

1. Intent-aware planning (product vs learning vs portfolio vs fun)
2. Multi-role interrogation before a line of code
3. Guard setup as mandatory, not optional
4. Branching before agentic sessions
5. OWASP woven into every phase, not a final checklist
6. Token efficiency as a learnable skill
7. Context window management explicitly taught
8. Prompt quality demonstrated per phase
9. Agentic session management as professional discipline
10. Portfolio genericness detection and coaching
