# Source extraction map

Use this map when deciding what to port from the analyzed upstream projects.

## Core rule
Do not merge the upstream projects as peers. Extract only the highest-leverage pieces and rebuild them into one master workflow.

## Extraction matrix

| Source project | Keep | Rebuild target | Do not carry over unchanged |
| --- | --- | --- | --- |
| shanyin-screenwriting-master | screenwriting method, stepwise writing flow, writing red lines, memory checkpoints, self-review habits | `writers/screenwriter.py`, screenplay prompt packs, `story_bible` generation | ad hoc project layout or any missing nonstandard skill packaging |
| Generative-Media-Skills core/media | provider-agnostic image and video primitives, task boundary between planning and execution | `adapters/image/*`, `adapters/video/*`, `runtime/orchestrator.py` | shell-first implementation style as the final runtime |
| Generative-Media-Skills library/motion/seedance-2 | director-grade video prompt grammar for camera, motion, lighting, and timing | `directors/video_director.py`, video prompt compiler templates | provider assumptions mixed into the global workflow |
| Generative-Media-Skills workflow library | language-to-workflow and node-based orchestration ideas | `runtime/orchestrator.py`, `runtime/state_machine.py` | hard dependency on the original workflow cli |
| dream-to-video-skill | queueing, sqlite state, worker separation, browser automation boundary, api and streaming ideas | `runtime/worker.py`, `runtime/repository.py`, adapter execution workers | project-specific prompt rules or any brand-specific magic strings |
| FireRed-OpenStoryline | session concept, edit history, long workflow context, graph mindset | session snapshots, rerun logic, scene-and-shot scoped updates | heavyweight platform pieces that are unrelated to your target sop |
| video-copy-analyzer | optional style mining and competitive analysis | later `analysis/` module, not mvp critical path | mvp dependency on external style analysis |

## Four extracted cores

1. **screenwriting core**: derive structured script outputs from story intent.
2. **orchestration core**: coordinate artifact creation and reruns.
3. **provider core**: abstract image and video providers behind adapters.
4. **execution core**: run queued tasks, persist state, and recover failures.

## Suggested port order

1. Port the data contracts and ids.
2. Port the screenwriting and shot-planning logic.
3. Port prompt compilation rules.
4. Port the provider adapters.
5. Port queue, repository, and worker runtime.
6. Add optional analysis or refinement modules later.
