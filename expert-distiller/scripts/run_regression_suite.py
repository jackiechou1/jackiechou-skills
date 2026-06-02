#!/usr/bin/env python3
"""Run lightweight regression checks for expert-distiller vnext."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'scripts'
TESTS = ROOT / 'tests'
FIXTURES = TESTS / 'fixtures'
GOLDEN = TESTS / 'golden'
PYTHON = sys.executable



def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))



def run_json(script_name: str, args: list[str]) -> dict:
    proc = subprocess.run(
        [PYTHON, str(SCRIPTS / script_name), *args],
        cwd=str(ROOT),
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(proc.stdout)



def run_text(script_name: str, args: list[str]) -> str:
    proc = subprocess.run(
        [PYTHON, str(SCRIPTS / script_name), *args],
        cwd=str(ROOT),
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout



def expect_equal(actual, expected, message: str) -> None:
    if actual != expected:
        raise AssertionError(f'{message}: expected={expected!r}, actual={actual!r}')



def run_slash_cases() -> list[str]:
    cases = load_json(FIXTURES / 'slash_cases.json')
    expected = load_json(GOLDEN / 'slash_expected.json')
    results: list[str] = []
    for case in cases:
        output = run_json('parse_slash_command.py', ['--style', case['input']])
        golden = expected[case['id']]
        for key, value in golden.items():
            expect_equal(output[key], value, f'slash {case["id"]} {key}')
        results.append(case['id'])
    return results



def run_role_prompt_cases() -> list[str]:
    cases = load_json(FIXTURES / 'role_prompt_cases.json')
    expected = load_json(GOLDEN / 'role_prompt_expected.json')
    results: list[str] = []
    for case in cases:
        output = run_text('build_role_debate_prompt.py', [case['style']])
        for needle in expected[case['id']]['contains']:
            if needle not in output:
                raise AssertionError(f'role prompt {case["id"]} missing substring: {needle}')
        results.append(case['id'])
    return results



def build_example_args(case_args: dict) -> list[str]:
    args: list[str] = []
    for key, value in case_args.items():
        cli_key = '--' + key.replace('_', '-')
        if isinstance(value, bool):
            if value:
                args.append(cli_key)
        else:
            args.extend([cli_key, str(value)])
    return args



def run_example_selection_cases() -> list[str]:
    cases = load_json(FIXTURES / 'example_selection_cases.json')
    expected = load_json(GOLDEN / 'example_selection_expected.json')
    results: list[str] = []
    for case in cases:
        output = run_json('select_example_context.py', build_example_args(case['args']))
        selected_files = [item['file'] for item in output['selected']]
        expect_equal(selected_files, expected[case['id']]['selected'], f'example selection {case["id"]}')
        results.append(case['id'])
    return results



def run_memory_merge_cases() -> list[str]:
    cases = load_json(FIXTURES / 'memory_merge_cases.json')
    expected = load_json(GOLDEN / 'memory_merge_expected.json')
    results: list[str] = []
    for case in cases:
        output = run_json(
            'merge_memory_cards.py',
            [
                str(FIXTURES / case['base_file']),
                str(FIXTURES / case['incoming_file']),
            ],
        )
        golden = expected[case['id']]
        expect_equal(output['decision'], golden['decision'], f'memory merge {case["id"]} decision')
        expect_equal(output['merged_card']['action'], golden['merged_action'], f'memory merge {case["id"]} action')
        if 'status' in golden:
            expect_equal(output['merged_card']['status'], golden['status'], f'memory merge {case["id"]} status')
        if 'must_include_alias' in golden:
            aliases = output['merged_card'].get('aliases', [])
            if golden['must_include_alias'] not in aliases:
                raise AssertionError(f'memory merge {case["id"]} missing alias {golden["must_include_alias"]}')
        results.append(case['id'])
    return results



def run_retrieval_cases() -> list[str]:
    cases = load_json(FIXTURES / 'retrieval_cases.json')
    expected = load_json(GOLDEN / 'retrieval_expected.json')
    cards_file = str(FIXTURES / 'retrieval_cards.json')
    results: list[str] = []
    for case in cases:
        output = run_json(
            'plan_memory_retrieval.py',
            [case['query'], cards_file, '--mode', case['mode'], '--limit', '3'],
        )
        selected_ids = [item['card']['card_id'] for item in output['selected']]
        expect_equal(selected_ids, expected[case['id']]['selected'], f'retrieval {case["id"]} selected')
        for banned in expected[case['id']].get('must_not_include', []):
            if banned in selected_ids:
                raise AssertionError(f'retrieval {case["id"]} unexpectedly included {banned}')
        results.append(case['id'])
    return results



def run_compile_plan_cases() -> list[str]:
    cases = load_json(FIXTURES / 'compile_plan_cases.json')
    expected = load_json(GOLDEN / 'compile_plan_expected.json')
    results: list[str] = []
    for case in cases:
        output = run_json('compile_execution_plan.py', [case['query']])
        golden = expected[case['id']]
        for key, value in golden['task'].items():
            expect_equal(output['task'][key], value, f'compile plan {case["id"]} task {key}')
        for framework in golden.get('frameworks_contains', []):
            if framework not in output['plan']['frameworks']:
                raise AssertionError(f'compile plan {case["id"]} missing framework {framework}')
        for contract in golden.get('outputs_contains', []):
            if contract not in output['plan']['output_contracts']:
                raise AssertionError(f'compile plan {case["id"]} missing output {contract}')
        primary_example = output['plan']['example_policy']['selected'][0]['file'] if output['plan']['example_policy']['selected'] else None
        expect_equal(primary_example, golden.get('primary_example'), f'compile plan {case["id"]} primary example')
        results.append(case['id'])
    return results



def run_assembly_cases() -> list[str]:
    cases = load_json(FIXTURES / 'assembly_cases.json')
    expected = load_json(GOLDEN / 'assembly_expected.json')
    results: list[str] = []
    for case in cases:
        args = [case['query']]
        for key, value in case.get('args', {}).items():
            args.extend(['--' + key.replace('_', '-'), str(value)])
        output = run_json('assemble_prompt_context.py', args)
        loaded_paths = [item['path'] for item in output['loaded_files']]
        for path in expected[case['id']].get('loaded_paths_contains', []):
            if path not in loaded_paths:
                raise AssertionError(f'assembly {case["id"]} missing loaded path {path}')
        prompt = output['prompt_markdown']
        for needle in expected[case['id']].get('prompt_contains', []):
            if needle not in prompt:
                raise AssertionError(f'assembly {case["id"]} missing prompt substring {needle}')
        if output['missing_files']:
            raise AssertionError(f'assembly {case["id"]} unexpectedly missing files: {output["missing_files"]}')
        results.append(case['id'])
    return results



def main() -> None:
    suites = [
        ('slash', run_slash_cases),
        ('role_prompt', run_role_prompt_cases),
        ('example_selection', run_example_selection_cases),
        ('memory_merge', run_memory_merge_cases),
        ('retrieval', run_retrieval_cases),
        ('compile_plan', run_compile_plan_cases),
        ('assembly', run_assembly_cases),
    ]
    completed: list[str] = []
    for suite_name, runner in suites:
        cases = runner()
        completed.append(f'{suite_name}:{len(cases)}')
    print(json.dumps({'status': 'ok', 'suites': completed}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
