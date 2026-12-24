"""Bootstrap a greenfield uv-managed Python project with tooling and agent hooks."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from string import Template

SKILL_ROOT = Path(__file__).resolve().parents[1]
RESOURCES_DIR = SKILL_ROOT / 'resources'
HOOKS_CATALOG_DIR = RESOURCES_DIR / 'hooks'

DEFAULT_PYTHON_VERSION = '3.15'
DEFAULT_HOOKS: tuple[str, ...] = ('python-quality-checks',)
DEV_DEPENDENCIES: tuple[str, ...] = (
    'ruff',
    'ty',
    'pytest',
    'pytest-cov',
    'pytest-randomly',
    'hypothesis',
    'prek',
)
STARTER_DIRS: tuple[str, ...] = ('docs/adr', 'tests', '.refs', '.notes')

GITIGNORE_ADDITIONS = """
# Testing & coverage
.hypothesis/
.coverage
.coverage.*
htmlcov/

# Workflow
.agents
.refs
.notes
"""

QUALITY_CHECKS_SECTION = """
## Quality Checks
- When you finish your turn, a hook runs `ruff` and `ty`, auto-fixes what it can, and reports any remaining issues. If it reports issues, fix them properly and end your turn again; if not, you are done.
- Leave `ruff` and `ty` to the hook: don't run them yourself, even to verify your work, and don't end your turn early just to trigger it. Exception: before handing modified Python files to a review or audit subagent mid-turn, run `ruff check --fix`, `ruff format`, and `ty check` and fix any reported issues first, since the hook won't have run yet.
- Don't loosen tool config, and don't use ignore comments (`# ruff: ignore`, `# noqa`, `# ty: ignore`, `# type: ignore`) or type escape hatches (`typing.Any`, `typing.cast`) unless strictly unavoidable. When unavoidable, add a brief inline explanation and scope any ignore comment to the specific rule name (e.g. `# ruff: ignore[line-too-long]`, `# ty: ignore[rule-name]`).
"""

PYTHON_VERSION_RE = re.compile(r'^\d+\.\d+$')
REQUIRES_PYTHON_RE = re.compile(r'^requires-python\s*=\s*"[^"]*"$', re.MULTILINE)


class BootstrapError(RuntimeError):
    """Raised when project bootstrapping fails validation or a subprocess step."""


def _available_hooks() -> list[str]:
    if not HOOKS_CATALOG_DIR.is_dir():
        return []
    return sorted(
        entry.name
        for entry in HOOKS_CATALOG_DIR.iterdir()
        if entry.is_dir() and (entry / 'hook.json').is_file()
    )


def _run(cmd: list[str], cwd: Path) -> None:
    env = {key: value for key, value in os.environ.items() if key != 'VIRTUAL_ENV'}
    completed = subprocess.run(cmd, cwd=cwd, env=env, check=False)
    if completed.returncode != 0:
        joined = ' '.join(cmd)
        msg = f'Command failed (exit {completed.returncode}): {joined}'
        raise BootstrapError(msg)


def _validate_inputs(target: Path, python_version: str, hooks: list[str]) -> None:
    if not PYTHON_VERSION_RE.match(python_version):
        msg = f'Python version must be MAJOR.MINOR (e.g. 3.15), got {python_version!r}.'
        raise BootstrapError(msg)

    if (target / 'pyproject.toml').exists():
        msg = f'Refusing to bootstrap non-greenfield directory (pyproject.toml exists in {target}).'
        raise BootstrapError(msg)

    available = set(_available_hooks())
    unknown = [hook for hook in hooks if hook not in available]
    if unknown:
        known = ', '.join(sorted(available)) or '(none)'
        msg = f"Unknown hook(s): {', '.join(unknown)}. Available hooks: {known}."
        raise BootstrapError(msg)


def _run_uv_init(
    target: Path,
    python_version: str,
    name: str | None,
    description: str | None,
    is_lib: bool,
) -> None:
    target.mkdir(parents=True, exist_ok=True)
    cmd = ['uv', 'init', '--managed-python', '--python', python_version]
    if is_lib:
        cmd.append('--lib')
    if name:
        cmd.extend(['--name', name])
    if description:
        cmd.extend(['--description', description])
    _run(cmd, cwd=target)


def _configure_pyproject(target: Path, python_version: str) -> tuple[str, str]:
    pyproject_path = target / 'pyproject.toml'
    original = pyproject_path.read_text()

    expected_spec = f'=={python_version}.*'
    updated, count = REQUIRES_PYTHON_RE.subn(
        f'requires-python = "{expected_spec}"',
        original,
        count=1,
    )
    if count != 1:
        msg = 'Could not locate requires-python line in generated pyproject.toml.'
        raise BootstrapError(msg)

    tools_block = (RESOURCES_DIR / 'pyproject-tools.toml').read_text().strip()
    final_text = f'{updated.rstrip()}\n\n{tools_block}\n'
    pyproject_path.write_text(final_text)

    parsed = tomllib.loads(final_text)
    project = parsed.get('project')
    tool = parsed.get('tool')
    if not isinstance(project, dict) or not isinstance(tool, dict):
        msg = 'Generated pyproject.toml is missing [project] or [tool] sections.'
        raise BootstrapError(msg)

    actual_spec = project.get('requires-python')
    if actual_spec != expected_spec:
        msg = f'Expected requires-python={expected_spec!r}, got {actual_spec!r}.'
        raise BootstrapError(msg)

    uv_table = tool.get('uv')
    if not isinstance(uv_table, dict) or uv_table.get('add-bounds') != 'exact':
        msg = 'Failed to verify [tool.uv] add-bounds = "exact" in pyproject.toml.'
        raise BootstrapError(msg)

    project_name = project.get('name')
    if not isinstance(project_name, str) or not project_name:
        msg = 'Could not determine project.name from pyproject.toml.'
        raise BootstrapError(msg)

    src_dir = target / 'src'
    package_dirs = (
        [p.name for p in src_dir.iterdir() if p.is_dir()] if src_dir.is_dir() else []
    )
    package_name = (
        package_dirs[0] if len(package_dirs) == 1 else project_name.replace('-', '_')
    )
    return project_name, package_name


def _normalize_starter_package(
    target: Path, project_name: str, package_name: str
) -> None:
    pkg_dir = target / 'src' / package_name
    init_file = pkg_dir / '__init__.py'
    if not init_file.is_file():
        return

    content = init_file.read_text()
    if 'def main() -> None:' in content:
        (pkg_dir / 'cli.py').write_text(
            f'"""Command-line entry point for {project_name}."""\n\n\n'
            'def main() -> None:\n'
            f'    """Run the {project_name} entry point."""\n'
            f"    print('Hello from {project_name}!')\n"
        )
        init_file.write_text(
            f'"""{project_name} package."""\n\n'
            f'from {package_name}.cli import main as main\n'
        )
    elif 'def hello() -> str:' in content:
        init_file.write_text(f'"""{project_name} package."""\n')


def _create_directories_and_gitignore(target: Path) -> None:
    for rel_dir in STARTER_DIRS:
        (target / rel_dir).mkdir(parents=True, exist_ok=True)

    gitignore_path = target / '.gitignore'
    existing = gitignore_path.read_text() if gitignore_path.is_file() else ''
    existing_lines = {line.strip() for line in existing.splitlines()}
    additions_lines = GITIGNORE_ADDITIONS.strip().splitlines()

    missing_entries = [
        line
        for line in additions_lines
        if line and not line.startswith('#') and line not in existing_lines
    ]
    if not missing_entries:
        return

    prefix = f'{existing.rstrip()}\n' if existing.strip() else ''
    gitignore_path.write_text(f'{prefix}\n{GITIGNORE_ADDITIONS.strip()}\n')


def _render_agents_md(
    target: Path,
    package_name: str,
    description: str | None,
    python_version: str,
    is_lib: bool,
    hooks: list[str],
) -> None:
    kind = 'library' if is_lib else 'application'
    project_summary = (
        f'a Python {kind} — {description}' if description else f'a Python {kind}'
    )
    quality_section = QUALITY_CHECKS_SECTION if 'python-quality-checks' in hooks else ''

    template = Template((RESOURCES_DIR / 'AGENTS.md.tmpl').read_text())
    rendered = template.substitute(
        package_name=package_name,
        project_summary=project_summary,
        python_version=python_version,
        quality_checks_section=quality_section,
    )

    agents_dir = target / '.agents'
    agents_dir.mkdir(parents=True, exist_ok=True)
    (agents_dir / 'AGENTS.md').write_text(rendered)


def _install_hooks(target: Path, hooks: list[str]) -> None:
    if not hooks:
        return

    agents_dir = target / '.agents'
    hooks_root = agents_dir / 'hooks'
    hooks_root.mkdir(parents=True, exist_ok=True)

    merged_config: dict[str, object] = {}
    for hook_name in hooks:
        source_dir = HOOKS_CATALOG_DIR / hook_name
        hook_json = json.loads((source_dir / 'hook.json').read_text())
        if not isinstance(hook_json, dict):
            msg = f'Invalid hook.json in {source_dir}: expected top-level JSON object.'
            raise BootstrapError(msg)

        for key, value in hook_json.items():
            if not isinstance(key, str):
                msg = (
                    f"Invalid hook key in {source_dir / 'hook.json'}: expected string."
                )
                raise BootstrapError(msg)
            if key in merged_config:
                msg = f'Duplicate hook key {key!r} while merging selected hooks.'
                raise BootstrapError(msg)
            merged_config[key] = value

        files_dir = source_dir / 'files'
        if files_dir.is_dir():
            shutil.copytree(files_dir, hooks_root / hook_name, dirs_exist_ok=True)

    (agents_dir / 'hooks.json').write_text(f'{json.dumps(merged_config, indent=2)}\n')


def _install_git_hooks(target: Path) -> None:
    if (target / '.git').exists():
        _run(['uv', 'run', 'prek', 'install'], cwd=target)


def _verify_project(target: Path) -> None:
    _run(['uv', 'run', 'prek', 'validate-config', 'pyproject.toml'], cwd=target)
    _run(['uv', 'run', 'ruff', 'format', '--check'], cwd=target)
    _run(['uv', 'run', 'ruff', 'check'], cwd=target)
    _run(['uv', 'run', 'ty', 'check'], cwd=target)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Bootstrap a greenfield uv-managed Python project.'
    )
    parser.add_argument(
        'target',
        nargs='?',
        default='.',
        help='Target directory for the new project (default: current directory).',
    )
    parser.add_argument('--name', help='Project name passed to `uv init --name`.')
    parser.add_argument('--description', help='Short project description.')
    parser.add_argument(
        '--python',
        default=DEFAULT_PYTHON_VERSION,
        help=f'Python MAJOR.MINOR version (default: {DEFAULT_PYTHON_VERSION}).',
    )
    parser.add_argument(
        '--app',
        action='store_true',
        help='Initialize a packaged application instead of a library (`uv init`).',
    )
    parser.add_argument(
        '--hook',
        action='append',
        dest='hooks',
        help='Hook name from resources/hooks/ to install (repeatable).',
    )
    parser.add_argument(
        '--no-hooks',
        action='store_true',
        help='Skip installing any hooks into .agents/.',
    )
    parser.add_argument(
        '--list-hooks',
        action='store_true',
        help='List available hooks in the master catalog and exit.',
    )
    parser.add_argument(
        '--skip-verify',
        action='store_true',
        help='Skip final ruff/ty verification checks.',
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the greenfield Python project bootstrap workflow.

    Args:
        argv: Optional CLI argument list; defaults to `sys.argv[1:]`.

    Returns:
        Exit status code (0 on success, 1 on bootstrap error).
    """
    args = _parse_args(argv)

    if args.list_hooks:
        for hook in _available_hooks():
            print(hook)
        return 0

    target = Path(args.target).resolve()
    selected_hooks: list[str] = (
        []
        if args.no_hooks
        else list(dict.fromkeys(args.hooks if args.hooks else DEFAULT_HOOKS))
    )

    is_lib = not args.app

    try:
        _validate_inputs(target, args.python, selected_hooks)
        _run_uv_init(target, args.python, args.name, args.description, is_lib)
        project_name, package_name = _configure_pyproject(target, args.python)
        _run(['uv', 'add', '--dev', *DEV_DEPENDENCIES], cwd=target)
        _normalize_starter_package(target, project_name, package_name)
        _create_directories_and_gitignore(target)
        _render_agents_md(
            target=target,
            package_name=package_name,
            description=args.description,
            python_version=args.python,
            is_lib=is_lib,
            hooks=selected_hooks,
        )
        _install_hooks(target, selected_hooks)
        _install_git_hooks(target)
        if not args.skip_verify:
            _verify_project(target)
    except BootstrapError as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1

    hooks_summary = ', '.join(selected_hooks) if selected_hooks else 'none'
    print(f'Bootstrapped {project_name} ({package_name}) in {target}')
    print(f'  Python: =={args.python}.* (uv-managed)')
    print(f"  Dev deps: {', '.join(DEV_DEPENDENCIES)}")
    print(f'  Hooks: {hooks_summary}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
