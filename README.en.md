<div align="center">
  <h1>YI Studio</h1>
  <p><strong>A local video-production studio for turning raw footage into edited, checked, human-approved videos.</strong></p>
  <p>
    <a href="README.md">Français</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">简体中文</a> ·
    <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.ar.md">العربية</a>
  </p>
  <p>
    <img alt="Status: active development" src="https://img.shields.io/badge/status-active%20development-f59e0b?style=flat-square">
    <img alt="Platform: Windows 11" src="https://img.shields.io/badge/platform-Windows%2011-0078D4?style=flat-square">
    <img alt="Documentation in six languages" src="https://img.shields.io/badge/README-6%20languages-2563EB?style=flat-square">
  </p>
  <p>
    <a href="#installation">Get started</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> ·
    <a href="docs/ETAT_ET_ROADMAP.md">Status and roadmap</a> · <a href="AGENTS.md">Contributing</a>
  </p>
</div>

> **Project status: active development.** YI Studio is a local production tool for Windows 11, not a SaaS service. Its immediate priority is vertical 9:16 Shorts; 16:9 is also supported. Some components are operational, while others are candidates or still need to be built. This README distinguishes those states.

## Overview

YI Studio helps a creator move from raw footage to a reviewable edit: transcription and rough cutting, an edit plan, subtitles and visual elements, rendering, quality checks, and human review. The creator retains editorial and creative control. Final export and any publication require the creator's approval.

The repository brings together two complementary parts:

- **Workflow pack** (`skills/`, `agents/`): procedures and roles for production stages.
- **`yi` studio** (`bin/yi`, `yi/`): local commands, data contracts, editing, rendering, review, and checks.

This is not yet a cloud platform, general-purpose video editor, or automated publishing system. The near-term goal is a reproducible, verifiable local workflow for short-form videos.

## What the repository provides

| Component | Purpose | Documented status |
|---|---|---|
| `skills/` and `agents/` workflows | Start a project, write, rough-cut, edit, package, prepare thumbnails, finish, and distribute | Pack is present; each workflow has its own scope |
| `yi` command | Install and verify tools, inspect a video project, analyze footage, assemble and check an edit | Implemented in `bin/yi` and `yi/` |
| Project contracts | Store project state, human decisions, transcription, scenes, and edit choices in versionable files | Documented in [`docs/CONTRAT.md`](docs/CONTRAT.md) |
| Rendering and runtimes | Compose scenes and produce video using suitable rendering tools | Motion DOM and FFmpeg available/tested; Remotion and HyperFrames remain candidates |
| Local review desk | Preview a version in a browser and submit timecoded feedback | `yi regie`, served on `127.0.0.1` |
| API orchestrator | Use a free or paid model for selected agent tasks, with explicit configuration | Optional; configured through environment variables |

### Production pipeline

```mermaid
flowchart TB
    A["Footage"] --> B["Transcription<br/>and rough cut"]
    B --> C["Scenes<br/>and decisions"]
    C --> D["Edit<br/>and render"]
    D --> E["Checks<br/>and review"]
    E --> F["Approved export<br/>9:16 / 16:9"]
```

1. **Set up the project.** `yi` reads and updates the video project's state.
2. **Analyze the footage.** Local whisper.cpp transcription and rough-cut tools help locate words and passages to review. Editorial decisions remain traceable.
3. **Describe the edit.** `scenes.json` stores scenes and elements; decision cards in `etat.json` and `reponses/` record human decisions.
4. **Assemble and render.** The assembler prepares tracks and elements. The runtime selector considers scene requirements and engines that are actually available/tested; it must not hide a missing engine behind a degraded fallback.
5. **Check and review.** Technical checks measure the output; the review desk supports timecoded feedback. Automated checks do not replace creative approval.
6. **Export.** The workflow can produce 9:16 and 16:9 formats. Human approval remains required before delivery or publication.

### Contracts and video-project structure

A working folder follows a versioned contract rather than an ad hoc collection of files:

- `projet.json` describes the project.
- `etat.json` and `reponses/` track stages and decision cards/responses.
- `mots.json` can store a word-level transcript.
- `scenes.json` describes the edit plan, timing, formats, sound, and elements.
- `realisation.json` can store related creative-direction choices.
- Stages and versions retain their outputs to support resuming work and review.

The detailed structures and rules are in [`docs/CONTRAT.md`](docs/CONTRAT.md).

## Quality checks and human review

The project separates measurable checks from creative judgment:

- **Technical:** file presence and properties, format, codec, dimensions, frame rate, duration, and streams.
- **Audio:** synchronization, loudness, peaks, clipping, and cuts.
- **Visual:** black frames, freezes, flashes, overflow, legibility, and safe areas.
- **Creative:** pacing, coherence, fidelity to the reference, and the suitability of choices; these require human review.

The local review desk brings together the player, transcript, and timecoded feedback. The creator can approve a version or request changes, distinguish feedback about this video from feedback about the style, and confirm submission. Review is therefore a workflow decision gate, not just a video player. Passing an automated check does not mean an edit is approved.

<a id="installation"></a>
## Installation

**Documented platform:** Windows 11 with PowerShell. Prerequisites: Python 3.11 or later, Node.js, Git, and `ffmpeg` and `ffprobe` available on `PATH`.

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

The installer prepares the tools managed by the project. Some runtimes or models may require additional setup; see [`docs/OUTILS.md`](docs/OUTILS.md) and [`INSTALLATION.md`](INSTALLATION.md). Installation time depends on the machine and required models.

## Quick start

From the repository root, common commands include:

```powershell
python bin\yi creer .\travail\demo --titre "Demo" --chaine "my-channel"
python bin\yi etat .\travail\demo
python bin\yi derush analyser .\travail\demo rushes/prise.mp4
python bin\yi monter plan .\travail\demo --format <format-id>
python bin\yi monter valider .\travail\demo
python bin\yi monter assembler .\travail\demo
python bin\yi monter controler .\travail\demo
python bin\yi regie .\travail\demo
```

This illustrates the general order; it is not a no-interaction run: stages may require files, card responses, or approval. `<format-id>` must be a format actually present in the project; run `python bin\yi monter formats` to inspect available formats. `monter controler` checks the conditions for review; `regie` starts the local server and opens the review page. Commands and formats can change; consult `python bin\yi --help` and the contracts.

In the review desk, the creator can preview the edit, navigate the transcript, and attach feedback to a timecode. Feedback is confirmed before submission. The server is designed to remain local; do not expose it on a network without reviewing the implications.

### API orchestrator (optional)

The orchestrator can be started separately:

```powershell
python yi_agent.py --travail mychannel
```

It supports a free or paid mode configured through the project's environment variables. Example placeholder configuration in a local `.env` file:

```dotenv
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=your-model:free
OPENROUTER_API_KEY=your-key
```

Choose one mode and one provider at a time. A request to an external provider may transmit the content needed for that request: do not send media, text, or sensitive information without explicit authorization. Never put a real key in the repository.

## Verification and tests

Available tests include Python tests and browser journeys. From the repository root:

```powershell
python -m unittest discover -s tests
node --test tests/test_regie_navigateur.cjs
```

The browser test requires the corresponding browser tools and dependencies. Run a test on the target machine before claiming it passes: results can vary with installed runtimes and hardware.

Inspect runtimes with:

```powershell
python bin\yi runtime etat
python bin\yi runtime choisir --besoins module_dom,sous_titres_mots
```

## Status, limitations, and roadmap

- **Present in the repository:** workflow pack, Python `yi` command, video-project contract, transcription/rough cut, assembly, checks, and local review desk.
- **Rendering:** the studio's Motion DOM engine and FFmpeg are available and tested. Remotion and HyperFrames demo kits have been rendered, but those engines are not connected to the runtime selector and have not been verified on other machines.
- **Important limitation:** a real production cycle has not yet demonstrated all advanced motion design (animated interfaces, inserts, and elaborate compositions). Subtitles alone are not evidence of that production level.
- **To build or prove:** several capabilities in the vision and roadmap, including image/research adapters and a real cycle featuring advanced motion design.

In the project documentation, **detected** means a tool was found, **available** means it can be invoked on the machine, **tested** means a concrete case was run, and **operational** means its quality and stability suit the use case. Finding a tool does not prove any of the later states.

See [`docs/ETAT_ET_ROADMAP.md`](docs/ETAT_ET_ROADMAP.md), [`docs/VISION.md`](docs/VISION.md), and [`docs/REGISTRE_CAPACITES.md`](docs/REGISTRE_CAPACITES.md) for the evolving status and priorities.

## Privacy and production principles

- **Local first:** the goal is to process media on the local machine. An external integration or request is not automatically risk-free.
- **Consent before transfer:** obtain explicit authorization before sending media, personal data, or project content to an external service, and check the provider's costs and policies.
- **Secrets:** keep keys in a local `.env` ignored by Git; use `.env.example` as a template with no real values.
- **Human approval:** editorial and creative decisions, final export, and any publication remain under the creator's control.
- **Sources and licenses:** attribute resources and check third-party component licenses in [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Repository map

```text
bin/yi                 CLI entry point
yi/                    Studio core: rough cut, editing, rendering, review, runtimes
yi_agent.py            Optional API orchestrator
skills/                Production workflows and style guides
agents/                Specialized pack roles
tests/                 Unit and browser tests
docs/                  Vision, architecture, contracts, tools, status, references
cycle_reel/            Versioned sample production cycle
```

## Documentation and contributing

- [Vision and principles](docs/VISION.md)
- [Repository architecture](docs/ARCHITECTURE.md) · [video-project contract](docs/CONTRAT.md)
- [Installation and tools](INSTALLATION.md) · [tools and portability](docs/OUTILS.md)
- [Current status and roadmap](docs/ETAT_ET_ROADMAP.md) · [capability register](docs/REGISTRE_CAPACITES.md)
- [Instructions for agents and contributors](AGENTS.md)
- [Third-party attribution and licenses](THIRD_PARTY.md)

Before changing the project, read [`AGENTS.md`](AGENTS.md), then the documents relevant to the change. Keep verified capabilities distinct from candidates and roadmap items; update the related documentation and tests with each change.
