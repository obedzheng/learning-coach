# learning-coach

**说一句「我要学习 X」，先得到一套能开始执行的方案，再逐题学习。** [中文使用指南](README.zh-CN.md) · [做饭、开车、LLM、Python 和 CSV 五种方案](examples/scope.md) · [MIT](LICENSE)

`learning-coach` is a platform-independent Agent Skill for turning one sentence into an adaptive learning program. Say **“I want to learn X”**—where X may be a skill such as cooking or driving, a tool or language such as Python or an LLM, or a concrete action such as “use Python to read data and export CSV”—and the coach produces a complete, editable starting plan, then teaches one verifiable step at a time. New learners do not need to understand the repository layout or create learner files first.

## What it does

- detects whether the request is a new course, a plan, lesson preparation, tutoring, review, or project practice;
- infers a reversible scope assumption and delivers a full default plan even when the user gives only a topic;
- defines observable outcomes, 3–6 stages or a single micro-lesson, milestones, assessment criteria, short/medium/long study units, first resources, constraints, and the first task;
- asks one high-value question, then adapts the plan rather than issuing a long intake form;
- starts each lesson with active recall, revisits prerequisites at the point of use, and waits for one real answer before proceeding;
- teaches concepts, mathematics, programming, experiments, projects, language/reading, and practical skills with different evidence and practice patterns;
- attaches inline sources to important claims and keeps a source/data/image ledger;
- records learner evidence, hints, mistakes, review queue, unresolved questions, and the next handoff when a project allows persistence;
- protects private learner data from the public Skill repository and works in chat-only mode with a handoff card.

It is a teaching protocol and prompt package, not a model, hosted service, LMS, timer, or guarantee of professional instruction. A host may optionally provide file I/O, web access, code execution, question widgets, or scheduling.

## One-sentence examples

```text
I want to learn cooking.
I want to learn how to drive safely.
I want to learn Python.
I want to learn LLMs.
I want to use Python to read a data file and export it as CSV.
```

For a topic-only request, the first response is not just a questionnaire. It should contain:

1. a reversible scope assumption and what is out of scope;
2. an observable final outcome;
3. a 3–6-stage outline (or one short task with 2–4 steps) with milestones and acceptance criteria;
4. 15/30/60-minute study options;
5. suggested methods and sources (or an explicit “verify sources first” status);
6. safety, legal, equipment, or supervision conditions where relevant;
7. the first small task and one high-value question, then stop and wait. The host should offer an offline/no-tool alternative when execution or network access is unavailable.

It should not generate every future lesson before receiving evidence. “Complete plan” means a complete route and near-term plan, not fabricated learner facts or completed learning.

## Use as a Skill

Import this whole directory into a host that supports [Agent Skills](https://agentskills.io/specification); `SKILL.md` is the entry point. For a file-capable coding agent, ask it to read `SKILL.md` and point it at a separate learning project. In chat-only tools, paste the entry instructions and save the handoff card manually.

A host with a project directory can initialize private learner records from the included templates. The optional Python script only creates missing skeleton files; the coach fills them from what the learner actually says or demonstrates. It never replaces notes, calls the network, or submits changes.

```sh
python3 scripts/init_workspace.py ../my-learning-project --topic "Python" --dry-run
# remove --dry-run only after checking the proposed paths
```

## Repository layout

- `SKILL.md` — entry point and task routing
- `references/` — startup, planning, lesson design, interaction, assessment, evidence, knowledge links, recovery, and evolution rules
- `assets/templates/` — project entry, learner records, lesson, exercise, and practice templates
- `examples/` — synthetic examples for a one-sentence start and project adapter
- `scripts/` — optional standard-library workspace initializer
- `tests/` — deterministic checks and behavioral acceptance scenarios

## Safety and privacy

Practical skills involving driving, heat, blades, electricity, chemicals, heights, animals, health, or regulated work require appropriate local training, supervision, equipment, and legal guidance. The Skill must not replace an instructor or make a remote learner perform a hazardous action. It should offer a safe theory or planning alternative when conditions are unknown.

The public repository uses blank learner templates and synthetic examples only. `local/` is a convention for private project data, not encryption. Do not commit it or assume `.gitignore` removes data already tracked. Review generated courses and source licenses before publishing.

## Development

```sh
python3 -B -m unittest discover -s tests -v
```

Use synthetic scenarios from `tests/scenarios.md`; verify both a file-capable host and a chat-only host. Do not treat static checks as proof of teaching quality. See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE).

## Status

Version `0.3.0` is an experimental, reusable Skill. It has deterministic package and initializer tests plus simulated cold-start behavior; long-term learning quality and compatibility with every host still require real-world validation.
