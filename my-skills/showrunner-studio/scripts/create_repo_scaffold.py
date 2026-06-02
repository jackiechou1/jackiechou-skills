#!/usr/bin/env python3
"""Create a runnable repository scaffold for the showrunner workflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from textwrap import dedent


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = content.splitlines()
    normalized = "\n".join(line[8:] if line.startswith("        ") else line for line in lines).lstrip("\n")
    path.write_text(normalized + ("\n" if normalized and not normalized.endswith("\n") else ""), encoding="utf-8")


def build_files(package_name: str) -> dict[str, str]:
    import_name = package_name.replace("-", "_")
    return {
        "README.md": f"""
        # {package_name}

        Development scaffold for a screenplay -> storyboard -> image -> video orchestration runtime.

        ## Modules
        - `writers/`: screenplay and story bible generation
        - `planners/`: scene and shot planning
        - `directors/`: image and video prompt compilers
        - `adapters/`: provider-specific execution adapters
        - `runtime/`: manifest assembly, queueing, repository, and worker coordination
        - `api/`: optional service boundary

        ## First steps
        1. Fill `.env.example` and map real provider secrets.
        2. Replace adapter stubs with live provider calls or browser automation.
        3. Extend the data models in `domain/models.py`.
        4. Replace placeholder planners with your actual screenwriting and storyboard logic.
        5. Run `python -m {import_name}.cli bootstrap examples/project_brief.json`.
        """,
        ".env.example": """
        LLM_PROVIDER=openai
        LLM_MODEL=gpt-5
        IMAGE_DEFAULT_PROVIDER=seedance-platform
        IMAGE_FALLBACK_PROVIDERS=z-image,midjourney
        VIDEO_DEFAULT_PROVIDER=seedance
        SEEDANCE_API_KEY=
        ZIMAGE_API_KEY=
        MIDJOURNEY_API_KEY=
        JIMENG_USERNAME=
        JIMENG_PASSWORD=
        STORAGE_ROOT=./data
        DB_URL=sqlite:///./data/showrunner.db
        """,
        "pyproject.toml": f"""
        [build-system]
        requires = ["setuptools>=68", "wheel"]
        build-backend = "setuptools.build_meta"

        [project]
        name = "{package_name}"
        version = "0.1.0"
        description = "Showrunner workflow scaffold"
        requires-python = ">=3.10"
        dependencies = []

        [project.scripts]
        {import_name}-cli = "{import_name}.cli:main"

        [tool.setuptools.packages.find]
        where = ["src"]
        """,
        f"src/{import_name}/__init__.py": "__all__ = ['__version__']\n__version__ = '0.1.0'\n",
        f"src/{import_name}/domain/__init__.py": "",
        f"src/{import_name}/writers/__init__.py": "",
        f"src/{import_name}/planners/__init__.py": "",
        f"src/{import_name}/directors/__init__.py": "",
        f"src/{import_name}/adapters/__init__.py": "",
        f"src/{import_name}/adapters/image/__init__.py": "",
        f"src/{import_name}/adapters/video/__init__.py": "",
        f"src/{import_name}/runtime/__init__.py": "",
        f"src/{import_name}/api/__init__.py": "",
        f"src/{import_name}/schemas.py": """
        REQUIRED_PACKAGE_FILES = [
            "project_brief.json",
            "story_bible.json",
            "character_bible.json",
            "scene_list.json",
            "shot_list.json",
            "image_tasks.json",
            "video_tasks.json",
            "run_manifest.json",
        ]
        """,
        f"src/{import_name}/domain/models.py": """
        from dataclasses import dataclass, field
        from typing import Any

        @dataclass
        class ProjectBrief:
            project_id: str
            title: str
            logline: str
            format: str
            target_duration_sec: int
            audience: str
            tone: str
            style_intent: str
            provider_preferences: dict[str, Any] = field(default_factory=dict)
            constraints: dict[str, Any] = field(default_factory=dict)

        @dataclass
        class Shot:
            scene_id: str
            shot_id: str
            shot_goal: str
            subject: str
            environment: str
            action: str
            camera: str
            lighting: str
            mood: str
            duration_sec: int
            continuity_refs: list[str] = field(default_factory=list)
            image_prompt_seed: str = ""
            video_prompt_seed: str = ""
        """,
        f"src/{import_name}/writers/screenwriter.py": """
        from .typing import StoryPackage

        def draft_story_package(brief: dict) -> StoryPackage:
            project_id = brief["project_id"]
            return {
                "project_id": project_id,
                "story_bible": {
                    "project_id": project_id,
                    "theme": brief.get("tone", "cinematic drama"),
                    "world_rules": ["keep visual continuity stable"],
                    "character_arcs": [],
                    "style_bible": {"palette": "muted cinematic"},
                    "continuity_notes": ["preserve wardrobe and prop anchors"],
                },
                "character_bible": {
                    "project_id": project_id,
                    "characters": [{
                        "character_id": "char-001",
                        "name": "protagonist",
                        "role": "lead",
                        "appearance": "define appearance from brief",
                        "wardrobe": "define wardrobe",
                        "voice": "define voice",
                        "motivation": "complete the mission",
                        "continuity_cues": ["stable silhouette", "signature prop"],
                    }],
                },
                "scene_list": {
                    "project_id": project_id,
                    "scenes": [{
                        "scene_id": "scene-001",
                        "scene_title": "opening image",
                        "location": "define from brief",
                        "time_of_day": "night",
                        "dramatic_purpose": "introduce the protagonist and premise",
                        "beats": ["arrival", "observation", "decision"],
                    }],
                },
                "screenplay_markdown": f"# {brief['title']}\\n\\nPlaceholder screenplay. Replace with Shanyin-derived logic.",
            }
        """,
        f"src/{import_name}/writers/typing.py": """
        from typing import TypedDict, Any

        class StoryPackage(TypedDict):
            project_id: str
            story_bible: dict[str, Any]
            character_bible: dict[str, Any]
            scene_list: dict[str, Any]
            screenplay_markdown: str
        """,
        f"src/{import_name}/planners/storyboard.py": """
        def build_shot_list(scene_list: dict, story_bible: dict) -> dict:
            project_id = scene_list["project_id"]
            shots = []
            for index, scene in enumerate(scene_list.get("scenes", []), start=1):
                shots.append({
                    "scene_id": scene["scene_id"],
                    "shot_id": f"shot-{index:03d}",
                    "shot_goal": scene.get("dramatic_purpose", "advance narrative"),
                    "subject": "main subject",
                    "environment": scene.get("location", "unknown location"),
                    "action": "placeholder action",
                    "camera": "medium shot, static",
                    "lighting": "soft cinematic light",
                    "mood": story_bible.get("theme", "cinematic"),
                    "duration_sec": 4,
                    "continuity_refs": ["style_bible"],
                    "image_prompt_seed": "placeholder storyboard image prompt",
                    "video_prompt_seed": "placeholder video prompt",
                })
            return {"project_id": project_id, "shots": shots}
        """,
        f"src/{import_name}/directors/image_director.py": """
        def compile_image_tasks(shot_list: dict, provider: str = "seedance-platform") -> dict:
            tasks = []
            for shot in shot_list.get("shots", []):
                tasks.append({
                    "task_id": f"img-{shot['shot_id']}",
                    "shot_id": shot["shot_id"],
                    "provider": provider,
                    "fallback_providers": ["z-image", "midjourney"],
                    "prompt": shot["image_prompt_seed"],
                    "negative_prompt": "low quality, broken anatomy, inconsistent face",
                    "reference_asset_ids": shot.get("continuity_refs", []),
                })
            return {"project_id": shot_list["project_id"], "tasks": tasks}
        """,
        f"src/{import_name}/directors/video_director.py": """
        def compile_video_tasks(shot_list: dict, image_tasks: dict, provider: str = "seedance") -> dict:
            image_by_shot = {task["shot_id"]: task for task in image_tasks.get("tasks", [])}
            tasks = []
            for shot in shot_list.get("shots", []):
                image_task = image_by_shot.get(shot["shot_id"])
                tasks.append({
                    "task_id": f"vid-{shot['shot_id']}",
                    "shot_id": shot["shot_id"],
                    "provider": provider,
                    "mode": "i2v" if image_task else "t2v",
                    "prompt": shot["video_prompt_seed"],
                    "reference_image_task_id": image_task["task_id"] if image_task else None,
                    "duration_sec": shot["duration_sec"],
                })
            return {"project_id": shot_list["project_id"], "tasks": tasks}
        """,
        f"src/{import_name}/adapters/image/base.py": """
        from typing import Protocol

        class ImageAdapter(Protocol):
            name: str
            def submit(self, task: dict) -> dict: ...
        """,
        f"src/{import_name}/adapters/image/seedance_platform.py": """
        class SeedancePlatformImageAdapter:
            name = "seedance-platform"
            def submit(self, task: dict) -> dict:
                return {"status": "stubbed", "provider": self.name, "task": task}
        """,
        f"src/{import_name}/adapters/image/zimage.py": """
        class ZImageAdapter:
            name = "z-image"
            def submit(self, task: dict) -> dict:
                return {"status": "stubbed", "provider": self.name, "task": task}
        """,
        f"src/{import_name}/adapters/image/midjourney.py": """
        class MidjourneyAdapter:
            name = "midjourney"
            def submit(self, task: dict) -> dict:
                return {"status": "stubbed", "provider": self.name, "task": task}
        """,
        f"src/{import_name}/adapters/video/base.py": """
        from typing import Protocol

        class VideoAdapter(Protocol):
            name: str
            def submit(self, task: dict) -> dict: ...
        """,
        f"src/{import_name}/adapters/video/seedance.py": """
        class SeedanceVideoAdapter:
            name = "seedance"
            def submit(self, task: dict) -> dict:
                return {"status": "stubbed", "provider": self.name, "task": task}
        """,
        f"src/{import_name}/runtime/repository.py": """
        import json
        from pathlib import Path

        class ProjectRepository:
            def __init__(self, root: str = "data") -> None:
                self.root = Path(root)
                self.root.mkdir(parents=True, exist_ok=True)

            def save_json(self, relative_path: str, payload: dict) -> Path:
                target = self.root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
                return target
        """,
        f"src/{import_name}/runtime/state_machine.py": """
        VALID_STATES = {
            "drafted",
            "planned",
            "queued",
            "submitted",
            "running",
            "succeeded",
            "failed",
            "needs_review",
            "approved",
            "rerun_requested",
        }
        """,
        f"src/{import_name}/runtime/worker.py": """
        def submit_all(tasks: list[dict], adapter) -> list[dict]:
            return [adapter.submit(task) for task in tasks]
        """,
        f"src/{import_name}/runtime/orchestrator.py": """
        import json
        from pathlib import Path

        from ..writers.screenwriter import draft_story_package
        from ..planners.storyboard import build_shot_list
        from ..directors.image_director import compile_image_tasks
        from ..directors.video_director import compile_video_tasks

        def load_json(path: str | Path) -> dict:
            return json.loads(Path(path).read_text(encoding="utf-8"))

        def build_project_package(brief_path: str | Path) -> dict:
            brief = load_json(brief_path)
            story = draft_story_package(brief)
            shot_list = build_shot_list(story["scene_list"], story["story_bible"])
            image_tasks = compile_image_tasks(shot_list)
            video_tasks = compile_video_tasks(shot_list, image_tasks)
            return {
                "project_brief": brief,
                "story_bible": story["story_bible"],
                "character_bible": story["character_bible"],
                "scene_list": story["scene_list"],
                "shot_list": shot_list,
                "image_tasks": image_tasks,
                "video_tasks": video_tasks,
            }
        """,
        f"src/{import_name}/api/main.py": """
        def healthcheck() -> dict:
            return {"status": "ok", "service": "showrunner-studio"}
        """,
        f"src/{import_name}/cli.py": """
        import argparse
        import json
        from pathlib import Path

        from .runtime.orchestrator import build_project_package

        def main() -> None:
            parser = argparse.ArgumentParser(prog="showrunner-cli")
            sub = parser.add_subparsers(dest="command", required=True)

            bootstrap = sub.add_parser("bootstrap")
            bootstrap.add_argument("brief")
            bootstrap.add_argument("--out", default="build")

            args = parser.parse_args()

            if args.command == "bootstrap":
                payload = build_project_package(args.brief)
                out = Path(args.out)
                out.mkdir(parents=True, exist_ok=True)
                for name, content in payload.items():
                    (out / f"{name}.json").write_text(
                        json.dumps(content, indent=2, ensure_ascii=False),
                        encoding="utf-8",
                    )
                print(f"wrote project package to {out}")

        if __name__ == "__main__":
            main()
        """,
        "examples/project_brief.json": json.dumps({
            "project_id": "demo-001",
            "title": "Midnight Glass",
            "logline": "A courier crosses a neon city carrying a memory that does not belong to her.",
            "format": "short-film",
            "target_duration_sec": 90,
            "audience": "festival sci-fi audience",
            "tone": "melancholic cyberpunk",
            "style_intent": "cinematic, moody, rain-soaked reflections",
            "provider_preferences": {
                "image_default_provider": "seedance-platform",
                "image_fallback_providers": ["z-image", "midjourney"],
                "video_default_provider": "seedance"
            },
            "constraints": {
                "language": "zh-CN",
                "aspect_ratio": "16:9"
            }
        }, indent=2, ensure_ascii=False),
        "examples/production_package/project_brief.json": json.dumps({
            "project_id": "demo-001",
            "title": "Midnight Glass",
            "logline": "A courier crosses a neon city carrying a memory that does not belong to her.",
            "format": "short-film",
            "target_duration_sec": 90,
            "audience": "festival sci-fi audience",
            "tone": "melancholic cyberpunk",
            "style_intent": "cinematic, moody, rain-soaked reflections",
            "provider_preferences": {"image_default_provider": "seedance-platform", "video_default_provider": "seedance"},
            "constraints": {"aspect_ratio": "16:9"}
        }, indent=2, ensure_ascii=False),
        "examples/production_package/story_bible.json": json.dumps({
            "project_id": "demo-001",
            "theme": "memory and identity",
            "world_rules": ["the city is always wet", "screens are omnipresent"],
            "character_arcs": [],
            "style_bible": {"palette": "cyan, magenta, steel"},
            "continuity_notes": ["keep courier coat silhouette stable"]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/character_bible.json": json.dumps({
            "project_id": "demo-001",
            "characters": [{
                "character_id": "char-001",
                "name": "Lin",
                "role": "courier",
                "appearance": "short dark hair, reflective raincoat",
                "wardrobe": "dark techwear coat",
                "voice": "quiet and precise",
                "motivation": "deliver the package",
                "continuity_cues": ["reflective silver seam", "black messenger bag"]
            }]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/scene_list.json": json.dumps({
            "project_id": "demo-001",
            "scenes": [{
                "scene_id": "scene-001",
                "scene_title": "rooftop exchange",
                "location": "neon rooftop",
                "time_of_day": "night",
                "dramatic_purpose": "introduce the courier and the impossible package",
                "beats": ["arrival", "exchange", "silent suspicion"]
            }]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/shot_list.json": json.dumps({
            "project_id": "demo-001",
            "shots": [{
                "scene_id": "scene-001",
                "shot_id": "shot-001",
                "shot_goal": "establish Lin on the rooftop",
                "subject": "Lin",
                "environment": "rainy neon rooftop",
                "action": "walks toward a blinking package case",
                "camera": "wide shot with slow push-in",
                "lighting": "cyan and magenta practical lights",
                "mood": "tense, melancholic",
                "duration_sec": 4,
                "continuity_refs": ["char-001", "scene-001"],
                "image_prompt_seed": "Lin on a rainy neon rooftop approaching a blinking package case",
                "video_prompt_seed": "Lin walks toward the package case as rain glows in neon light"
            }]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/image_tasks.json": json.dumps({
            "project_id": "demo-001",
            "tasks": [{
                "task_id": "img-shot-001",
                "shot_id": "shot-001",
                "provider": "seedance-platform",
                "fallback_providers": ["z-image", "midjourney"],
                "prompt": "Lin on a rainy neon rooftop approaching a blinking package case",
                "negative_prompt": "low quality, broken anatomy",
                "reference_asset_ids": ["char-001", "scene-001"]
            }]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/video_tasks.json": json.dumps({
            "project_id": "demo-001",
            "tasks": [{
                "task_id": "vid-shot-001",
                "shot_id": "shot-001",
                "provider": "seedance",
                "mode": "i2v",
                "prompt": "Lin walks toward the package case as rain glows in neon light",
                "reference_image_task_id": "img-shot-001",
                "duration_sec": 4
            }]
        }, indent=2, ensure_ascii=False),
        "examples/production_package/run_manifest.json": json.dumps({
            "project_id": "demo-001",
            "version": "0.1",
            "defaults": {"image": "seedance-platform", "video": "seedance"},
            "image_tasks": ["img-shot-001"],
            "video_tasks": ["vid-shot-001"],
            "retry_policy": {"max_attempts": 2},
            "storage": {"root": "./data"},
            "ordering": ["image:img-shot-001", "video:vid-shot-001"]
        }, indent=2, ensure_ascii=False),
        "tests/test_smoke.py": f"""
        import json
        from pathlib import Path

        from {import_name}.runtime.orchestrator import build_project_package

        def test_build_project_package(tmp_path: Path):
            brief = tmp_path / "brief.json"
            brief.write_text(json.dumps({{
                "project_id": "demo-001",
                "title": "Demo",
                "logline": "Test",
                "format": "short-film",
                "target_duration_sec": 60,
                "audience": "general",
                "tone": "cinematic",
                "style_intent": "clean",
                "provider_preferences": {{}},
                "constraints": {{}}
            }}), encoding="utf-8")
            payload = build_project_package(brief)
            assert payload["project_brief"]["project_id"] == "demo-001"
            assert "shot_list" in payload
        """,
        "docs/integration-map.md": """
        # Integration map

        This repo is the development target for the Showrunner Studio skill.
        Replace each placeholder module with the extracted logic you port from your analyzed upstream projects.
        """,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--package", default="showrunner-studio-devkit")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    root = Path(args.output).resolve()
    if root.exists() and any(root.iterdir()) and not args.force:
        raise SystemExit(f"output directory already exists and is not empty: {root}")
    root.mkdir(parents=True, exist_ok=True)

    for relative_path, content in build_files(args.package).items():
        write(root / relative_path, content)

    print(f"created scaffold at {root}")


if __name__ == "__main__":
    main()
