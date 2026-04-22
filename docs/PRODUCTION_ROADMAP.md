# Zawadi Agent Production Roadmap

## Why this document exists

The current repo proves the core interaction pattern:

- take an unstructured client brief
- extract missing details
- draft a proposal
- search for context
- generate a report
- send an approved email

That is a good workshop foundation, but it is not yet a product. This document describes how to evolve the project into a production-ready system with stronger tooling, safer operations, and a real user-facing prototype that can be tested in live environments.

The Zawadi use case remains the anchor example, but the roadmap is intentionally broader. The same platform can serve freelancers, small agencies, consultants, tradespeople, recruiters, event planners, and SMB operators who handle repetitive client conversations.

## Product thesis

The product is not just "an agent that writes proposals."

The product is a client-workflow copilot for service businesses. It should help operators move from inbound lead to qualified brief, estimate, proposal, follow-up, payment readiness, and job handoff with less manual effort.

## Current state

What the repo does today:

- packages an ADK agent
- drafts proposals from extracted fields
- performs basic web search
- generates a `.docx` market analysis report
- sends email through SMTP after approval

What is missing for production:

- authenticated end-user interface
- persistent storage
- conversation memory across sessions
- user accounts and tenant isolation
- structured observability
- retries, queueing, rate limiting, and failure recovery
- permissioned tool access
- secure secret handling
- tests and CI
- deployment pipeline
- audit trails
- human review workflows (Human in the Loop (HITL))
- channel integrations users actually live in

## Production-ready target

A production-ready version should support:

- multi-user access with clear ownership of conversations, drafts, contacts, and generated artifacts
- human-in-the-loop approval before high-impact actions like sending email, changing prices, or sharing documents
- configurable tools per workspace, role, or plan
- persistent memory for client context, previous jobs, pricing preferences, and reusable templates
- channel-based intake through web chat, WhatsApp, email, and form submissions
- structured records for leads, briefs, proposals, tasks, invoices, and follow-ups
- safe execution boundaries and action logging
- analytics on time saved, conversion, response quality, and revenue impact

## Product surface

The first real product should have four surfaces:

1. A client intake surface
2. An operator workspace
3. An agent orchestration layer
4. A tool and data layer

### 1. Client intake surface

This is how new work enters the system:

- web form
- landing page chat widget
- WhatsApp intake
- forwarded email parsing
- manual paste-in by the operator

### 2. Operator workspace

This is the user-facing prototype for Zawadi and similar users:

- inbox of new leads and conversations
- brief completeness score
- generated proposal drafts
- editable pricing suggestions
- send-for-approval and send-now actions
- task and follow-up timeline
- document center for proposals, briefs, reports, and contracts

### 3. Agent orchestration layer

This is where the agent logic matures:

- intake agent to classify and structure inbound requests
- sales agent to draft proposals and follow-ups
- research agent to gather market and client context
- operations agent to create tasks, deadlines, and handoff notes
- memory layer that retrieves client history and pricing guidance

### 4. Tool and data layer

This is where the product becomes useful beyond prompting:

- CRM storage for contacts, leads, and opportunities
- document generation
- outbound communication tools
- calendar scheduling
- payments and invoicing
- analytics and reporting
- file storage and retrieval

## Recommended product architecture

### Frontend

Use a small but real web app instead of only the ADK dev UI.

Recommended stack:

- Next.js or React frontend
- authenticated dashboard
- lead inbox
- conversation view
- proposal editor
- document viewer
- activity timeline

### Backend

Recommended API shape:

- Python FastAPI service for application APIs
- ADK agent runtime as an internal service layer
- background worker for long-running jobs
- webhook handlers for channel integrations

### Data layer

Recommended baseline:

- Postgres for structured application data
- object storage for generated files
- Redis for short-lived queues, caching, and rate controls
- optional vector store only if retrieval use cases become real

### Deployment

Reasonable first production target:

- Cloud Run or similar managed container platform
- managed Postgres
- managed object storage
- managed secret store
- managed logging and alerting

## Core domain model

The app should stop treating everything as raw chat.

Key records:

- user
- workspace
- contact
- lead
- conversation
- brief
- proposal
- quote or estimate
- generated document
- follow-up task
- outbound message
- tool execution log

Each record should have:

- owner
- workspace ID
- status
- timestamps
- audit metadata

## Functional roadmap

### Phase 0: Stabilize the foundation

Goal:

- make the current repo safe to build on

Deliverables:

- API service skeleton
- environment-based config split by local, staging, production
- structured logging
- tests for core tool behavior
- CI for lint, type checks, and tests
- staging deployment path

Acceptance criteria:

- one command to run locally
- one command or workflow to deploy staging
- proposal generation is tested
- document generation is tested
- email action requires explicit approval in code and UI

### Phase 1: Build a real operator prototype

Goal:

- let a real user manage leads in a browser

Deliverables:

- sign-in for one pilot workspace
- dashboard with lead list
- conversation detail view
- form to paste a raw brief
- agent-generated proposal draft
- editable proposal before send
- status tracking for new, qualified, draft-ready, sent, won, lost

Acceptance criteria:

- Zawadi can process a lead end to end without opening the ADK dev UI
- generated outputs are saved and reloadable
- each action is visible in the timeline

### Phase 2: Expand real-world tool access

Goal:

- connect the agent to actual work tools users depend on

Priority tools:

- Gmail or Outlook API
- Google Calendar scheduling
- Google Drive or Dropbox storage
- WhatsApp Business or Twilio messaging
- Notion or Airtable sync
- invoicing or payment links

Acceptance criteria:

- the operator can approve and send an email from the product
- the agent can schedule a call after confirmation
- proposal files are stored and retrievable
- inbound messages can create or update leads

### Phase 3: Multi-step workflow automation

Goal:

- move from single actions to coordinated business workflows

Capabilities:

- lead qualification checklist
- automatic reminder drafting
- pricing recommendation based on history and segment
- follow-up automation with approval checkpoints
- handoff from sales flow to delivery flow

Acceptance criteria:

- repeated manual tasks are converted to reusable playbooks
- every automated step has a clear trigger, guardrail, and owner

### Phase 4: Multi-tenant production release

Goal:

- support multiple users and businesses safely

Deliverables:

- workspace isolation
- role-based access controls
- usage metering
- plan-based tool permissions
- billing hooks
- support workflows

Acceptance criteria:

- one workspace cannot access another workspace's data
- admin, operator, and viewer roles behave differently
- high-risk tools can be disabled per tenant

## Tool access roadmap

The tool layer is where most of the product value will come from. It needs to be broader, safer, and permissioned.

### Tier 1 tools: Immediate value

- email send and reply drafting
- calendar booking
- contact lookup
- proposal and quote generation
- document export to PDF and docx
- web research

### Tier 2 tools: Workflow power

- CRM update
- task creation
- reminder scheduling
- invoice generation
- payment link creation
- file upload and retrieval

### Tier 3 tools: Strategic leverage

- competitor and market intelligence enrichment
- contract generation
- e-sign workflow
- voice note transcription
- multilingual response drafting
- analytics dashboards

### Tool access model

Every tool should declare:

- what it can do
- what inputs it needs
- what permissions are required
- whether human approval is mandatory
- what gets logged
- what recovery action exists if it fails

Recommended permission classes:

- read-only
- draft-only
- approval-required
- auto-executable
- admin-only

Recommended approval-required actions:

- sending email
- sending WhatsApp messages
- modifying pricing
- creating invoices
- sharing documents externally
- deleting records

## User-facing prototype vision

The first serious prototype should feel like an "AI operating desk" for a solo operator or small team.

### Main screens

#### 1. Lead Inbox

- new inquiries sorted by urgency
- intake source badge
- quick preview of missing brief fields
- suggested next action

#### 2. Conversation Workspace

- original client message
- extracted structured brief
- agent reasoning summary in operator-friendly language
- proposal draft
- follow-up draft
- approval buttons for risky actions

#### 3. Pricing Desk

- saved service packages
- pricing recommendations
- margin hints
- market research snapshots

#### 4. Document Center

- generated proposals
- market reports
- contracts
- version history

#### 5. Settings and Tool Access

- channel connections
- email settings
- templates
- approval rules
- user roles

## Prototype user flows

### Flow A: Raw lead to approved proposal

1. A lead arrives by WhatsApp or web form.
2. The intake agent extracts the brief and flags missing data.
3. The operator answers one or two missing questions.
4. The sales agent drafts a proposal and subject line.
5. The operator edits pricing or tone if needed.
6. The operator approves send.
7. The message, document, and timeline are saved.

### Flow B: Market analysis on demand

1. The operator selects a lead or service category.
2. The research agent gathers current context.
3. The app generates a concise analysis and a downloadable file.
4. The operator reuses the output in pricing or sales conversations.

### Flow C: Follow-up and recovery

1. A proposal sits untouched for three days.
2. The app suggests a follow-up draft.
3. The operator approves or edits it.
4. The app logs the send and schedules the next reminder.

## Real-environment pilot plan

The product should be tested in a controlled live pilot before broad release.

### Pilot cohort

Start with:

- 3 to 5 freelancers
- 1 small agency
- 1 service-led SMB outside design

Suggested non-design categories:

- photographers
- social media managers
- tutors
- consultants
- event planners
- cleaning services
- repair and maintenance businesses

### Pilot duration

- 4 to 6 weeks

### Pilot success metrics

- time from inbound lead to first draft
- percentage of leads converted to structured briefs
- percentage of proposals sent
- response time reduction
- operator satisfaction
- proposal acceptance rate
- number of manual steps removed

### Pilot operating rules

- approval required for all outbound communication
- all generated outputs remain editable
- no silent automation in the pilot
- every tool action is logged
- weekly feedback interviews with users

## Non-functional requirements

### Reliability

- queue long-running jobs
- retries with backoff for external APIs
- idempotency for webhook processing
- dead-letter handling for failed jobs

### Security

- managed secret storage
- encrypted data at rest and in transit
- scoped API credentials per integration
- audit logging for outbound actions
- tenant isolation at the data layer

### Compliance and trust

- clear human approval boundaries
- consent-aware channel usage
- export and delete workflows
- retention policy for conversation and client data

### Observability

- trace every agent run
- log tool invocations with outcome and latency
- track token usage and cost
- surface user-visible errors cleanly
- alert on repeated external integration failures

## Testing strategy

### Unit tests

- proposal tool behavior
- pricing validation
- document generation
- email payload construction
- permission checks

### Integration tests

- database writes and reads
- external email provider sandbox
- storage upload flow
- webhook intake flow

### Agent evaluation

- extraction accuracy from messy real briefs
- hallucination checks on market claims
- action selection quality
- instruction-following under incomplete data

### Human QA

- operator reviews of tone and usefulness
- usability tests on the dashboard
- workflow timing under real usage

## Suggested implementation backlog

### Sprint 1

- create `app/` or `api/` service skeleton
- add database models
- persist conversations and proposals
- add tests for existing tools
- add lint and CI

### Sprint 2

- build dashboard shell
- add lead list and conversation screen
- wire proposal generation through the backend
- save proposal versions

### Sprint 3

- add approval workflow for email
- integrate real email provider
- add activity timeline
- add document storage

### Sprint 4

- add WhatsApp or Twilio intake
- add scheduling integration
- add follow-up suggestions
- onboard first pilot users

### Sprint 5

- instrument analytics
- harden auth and permissions
- improve failure handling
- refine onboarding and templates

## Recommended feature bets

If the goal is to impress real users quickly, prioritize:

- brief extraction from messy messages
- one-click polished proposal drafting
- approval-based sending
- automatic follow-up reminders
- reusable pricing and template memory

If the goal is to build defensibility, prioritize:

- persistent customer context
- workflow playbooks by business type
- channel integrations
- analytics tied to revenue outcomes

## Expansion beyond the original use case

The design-freelancer scenario is a good wedge, but the product should generalize to:

- agencies managing inbound leads
- consultants responding to RFQs
- field service businesses scheduling jobs
- educators handling enrollments
- recruiters qualifying candidates and clients

The right abstraction is:

- inbound request
- qualification
- recommendation
- draft output
- approval
- send or execute

That abstraction can support many verticals without rebuilding the whole system.

## Risks and mitigation

### Risk: The agent sounds impressive but does not save real time

Mitigation:

- measure workflow time saved, not only chat quality
- bias toward action compression and reusable templates

### Risk: Tool access becomes dangerous

Mitigation:

- default to approval-required actions
- require explicit permission classes
- log all actions

### Risk: External integrations become brittle

Mitigation:

- isolate integrations behind adapters
- add retries, fallbacks, and sandbox testing

### Risk: Market research outputs become unreliable

Mitigation:

- show sources
- separate raw findings from generated recommendations
- require human review for client-facing claims

## Milestone view

### Milestone 1: Internal demo

- browser UI
- persistent leads
- proposal drafting
- no real external sends yet

### Milestone 2: Controlled live pilot

- real email sending with approval
- real file storage
- real pilot users
- analytics and logs

### Milestone 3: Public beta

- multi-user workspace
- channel integrations
- role-based access
- support and onboarding

### Milestone 4: Commercial launch

- usage billing
- admin controls
- operational runbooks
- SLA targets

## Recommendation

Do not jump straight from the current repo to a "fully autonomous agent" pitch.

The strongest path is:

1. ship an operator-first workflow product
2. add real tool access with strict approval controls
3. prove time saved and conversion lift in a pilot
4. only then expand toward deeper automation

That path is more credible, safer, and more likely to produce a usable product.
