# SteadyRepo

**Build with AI. Keep your project on track.**

[简体中文](README.zh-CN.md) · [Create a project](https://github.com/damon0504/steadyrepo/generate) · [Contribute](CONTRIBUTING.md)

A lightweight, repository-first harness for building software with AI agents — with persistent context, verifiable delivery, and safe handoffs.

Tell your coding agent what you want to build. SteadyRepo gives it a shared set of project rules, a place to record decisions and progress, and tools to check its work. Your project lives in the repository, not in one long chat.

You do not need to manage every engineering step yourself. You still decide what to build, approve important changes, and judge the actual product.

## Why SteadyRepo?

| Without a shared project harness | With SteadyRepo |
| --- | --- |
| Repeat the project context in every new chat | Product, architecture, and progress are recorded in the repository |
| An agent starts coding before the task is clear | Define the scope and what counts as done first |
| "Done" is just a message from the agent | Run real checks and retain evidence tied to the version being verified |
| A failed or interrupted session is hard to pick up | Inspect the run record, diagnose the problem, and recover safely |
| Multiple tasks and edits become hard to untangle | Work on one independent task at a time, with explicit handoffs |

## Quick start

You'll need Git, Python 3.9 or later, and an AI coding agent that can read and edit local files and run terminal commands. Start with Codex; see the [support and limits](#support-and-limits) below.

1. Open the [original project repository](https://github.com/damon0504/steadyrepo), click **Use this template → Create a new repository**, and give your new project a name. Leave **Include all branches** unchecked.
2. Clone **your new repository** to your computer (GitHub Desktop or your preferred Git client is fine), and open that folder in Codex.
3. Send your agent this message. Replace the example with your own idea:

```text
Follow AGENTS.md to initialize this project and check that the harness works.
I want to build a simple web app for tracking my subscriptions.
Help me define the product, the first task, and its acceptance criteria.
Ask me only when a major decision or permission is needed.
```

Your agent should set up the project, configure its real development and test commands, and guide you through any necessary permissions. Review the proposed product scope before proceeding. Review repository code and hooks before allowing them to run.

A blank template does not contain a working application or product tests. Those are created for your own project. A successful harness check does not mean your application has passed its tests.

## Everyday use

You can keep working through ordinary conversation. No special prompt syntax is required.

| Say this to your agent | What the harness helps it do |
| --- | --- |
| Build the first version of this feature. | Define the task, implement it, verify the result, and save the work |
| Continue the project. | Read the current state and resume the appropriate task |
| What has been completed so far? | Read project progress and verification evidence |
| Something broke. Find and fix the problem. | Inspect recorded failures, reproduce the issue, and verify the fix |

For example, when you ask for a login feature, the agent records what must work (including failure cases), implements the feature, runs relevant checks, and records the result. Complex or high-risk changes require independent acceptance under the project rules. If a required check cannot run, the task is not treated as verified.

## How it works

```text
Your goal
    ↓
Define the task and acceptance criteria
    ↓
Implement one task at a time
    ↓
Run checks and review the result
    ↓
Save evidence, update the project, and commit
    ↓
Continue or safely hand off to a new session
```

SteadyRepo combines three things:

- **Persistent project context** — Product goals, architecture, decisions, task status and handoffs stay in Markdown files.
- **Repeatable checks** — A single local CLI, document checks, Git hooks, a task lock, and version-linked acceptance evidence help prevent incorrect completion claims.
- **Runtime visibility** — Local run records capture key operations and failures. The agent can use them to investigate problems and recover. Codex hooks add visibility into supported events when enabled and trusted.

The core harness uses Python's standard library and Git. It does not add a database or hosted monitoring service. Your application can use its own technology stack and dependencies.

## Project structure

| Where | What it contains |
| --- | --- |
| `AGENTS.md` | Instructions for your coding agent |
| `docs/` | Product definition, architecture, decisions, tasks, progress and handoffs |
| `src/` | A starting location for your application's code |
| `tests/` | Product tests, acceptance scenarios and evidence as your project grows |
| `.harness/` | The local tools and verification rules |
| `.githooks/`, `.codex/` | Local Git checks and Codex event integration |

You can adapt the application's code layout and commands to its technology stack. The harness keeps the shared project conventions.

## Support and limits

The v1.0 release was validated in a local macOS environment with Git, Python and a trusted Codex client; it also exercised Python and Node-based product tests. Other operating systems, production deployments, browser UI and mobile-device testing were not part of that release validation. Other coding agents may be able to use the shared documents and CLI, but their integrations have not been verified. The current core project documents and task conventions are in Chinese.

The harness helps detect errors and preserve evidence; it does not guarantee that AI-generated software is correct, secure or production-ready. Local Git checks and task coordination are not a security sandbox. Independent review requires an actual independent reviewer where the rules require it. The agent may need your approval for external services, credentials, spending or major product decisions. Do not put secrets or private customer data in evidence or issue reports.

For technical details, see [the project rules](AGENTS.md), [acceptance rules](.harness/evaluation.md), [observability and recovery](.harness/observability.md), and the [v1.0 release report](https://github.com/damon0504/steadyrepo/blob/main/tests/evidence/release-v1/report.md), including its remaining limitations.

<details>
<summary>Optional: inspect the local harness from a terminal</summary>

Run these in your own project's repository root:

```sh
python3 .harness/harness.py setup
python3 .harness/harness.py status
python3 .harness/harness.py doctor
python3 .harness/harness.py verify --harness-only
```

`setup` enables the repository's Git hooks when compatible with your existing configuration. It does not automatically grant Codex hook trust. `verify --harness-only` checks the harness itself; the application requires its own configured tests. Product commands are stored in `.harness/config.json`.

</details>

## Use or contribute?

| Branch | Purpose |
| --- | --- |
| [`template`](https://github.com/damon0504/steadyrepo/tree/template) (default) | A clean starter for your own project, without the upstream project's maintenance tools or historical evidence |
| [`main`](https://github.com/damon0504/steadyrepo/tree/main) | The harness development and maintenance branch, with its design specification, regression tests, health metrics and release tools |

Want to build your own application? [Create a repository from the template](https://github.com/damon0504/steadyrepo/generate).

Want to improve SteadyRepo itself? Fork the project, branch from `main`, and open a pull request **against `main`**, not `template`. Improvements are reviewed on `main` before a verified template is published. Start with the [contribution guide](CONTRIBUTING.md). Bug reports, reproducible examples, documentation fixes and small, evidence-backed improvements are welcome.

[Report an issue](https://github.com/damon0504/steadyrepo/issues) · [Releases](https://github.com/damon0504/steadyrepo/releases) · [Design principles](.harness/principles.md)

## License

[MIT](LICENSE). This is an independent open-source project; it is not an official Codex or OpenAI product.
