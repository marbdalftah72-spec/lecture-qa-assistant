# GitHub features — Lecture Q&A Assistant

![GitHub](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-Issues-181717?logo=github&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-Pull%20Requests-8250DF?logo=github&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-Discussions-1F883D?logo=github&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-Wiki-0969DA?logo=github&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-Projects-BF3989?logo=github&logoColor=white) ![Git](https://img.shields.io/badge/Git-workflow-F05032?logo=git&logoColor=white)

Lecture question answering with BM25 retrieval, citations, and abstention when evidence is weak.

| Feature | Logo | What is set up in this repository | Link |
|---|---|---|---|
| Actions | ![GitHub](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white) | CI workflow defined (syntax/health check on push and pull request to `main`, plus manual runs); committing the workflow file requires the workflows permission on the connected GitHub App | [Actions](https://github.com/marbdalftah72-spec/lecture-qa-assistant/actions) |
| Issues | ![GitHub](https://img.shields.io/badge/GitHub-Issues-181717?logo=github&logoColor=white) | Structured bug-report and feature-request forms with a Discussions contact link | [Issues](https://github.com/marbdalftah72-spec/lecture-qa-assistant/issues) |
| Pull requests | ![GitHub](https://img.shields.io/badge/GitHub-Pull%20Requests-8250DF?logo=github&logoColor=white) | Pull-request template with summary, change type, and verification checklist | [Pull requests](https://github.com/marbdalftah72-spec/lecture-qa-assistant/pulls) |
| Discussions | ![GitHub](https://img.shields.io/badge/GitHub-Discussions-1F883D?logo=github&logoColor=white) | Discussion forms for General, Ideas, and Q&A categories | [Discussions](https://github.com/marbdalftah72-spec/lecture-qa-assistant/discussions) |
| Wiki | ![GitHub](https://img.shields.io/badge/GitHub-Wiki-0969DA?logo=github&logoColor=white) | Wiki home outline below, ready to publish as the first Wiki page | [Wiki](https://github.com/marbdalftah72-spec/lecture-qa-assistant/wiki) |
| Projects | ![GitHub](https://img.shields.io/badge/GitHub-Projects-BF3989?logo=github&logoColor=white) | Project-board plan below with columns and starter cards | [Projects](https://github.com/marbdalftah72-spec/lecture-qa-assistant/projects) |

> Discussions, Wiki, and Projects tabs are switched on in repository
> Settings. The forms and plans in this repository take effect as soon as
> each tab is enabled; nothing here replaces existing content.

## Wiki home outline ![GitHub](https://img.shields.io/badge/GitHub-Wiki-0969DA?logo=github&logoColor=white)

1. **Overview** — what Lecture Q&A Assistant does and who it serves.
2. **Getting started** — installation, first run, and a minimal example.
3. **Architecture** — main components and how data flows between them.
4. **Evaluation** — how quality is measured and what the current results are.
5. **FAQ** — common questions, linked to Discussions answers.

## Project board plan ![GitHub](https://img.shields.io/badge/GitHub-Projects-BF3989?logo=github&logoColor=white)

Columns: **Backlog → Ready → In progress → In review → Done**

Starter cards:

- Grow the lecture evaluation set
- Tune BM25 parameters against recall
- Add citation-format examples

## How work flows ![Git](https://img.shields.io/badge/Git-workflow-F05032?logo=git&logoColor=white)

Discussion (idea or question) → Issue (confirmed, scoped work) →
Project card (tracked) → Pull request (template + Actions check) →
Wiki/README update when behaviour changes.
