"""AI Agent Config category - 11 checklist items for Claude Code agent settings."""

from __future__ import annotations

import json
from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.core.checklist import ChecklistItem, ChecklistResult

CATEGORY = "AI 에이전트 설정"

ITEMS = [
    ChecklistItem("3.1", "settings.json 존재", ".claude/settings.json이 존재하는가", "A", CATEGORY),
    ChecklistItem("3.2", "permissions 설정", "settings.json에 permissions가 설정되어 있는가", "B", CATEGORY),
    ChecklistItem("3.3", "hooks 설정", ".claude/hooks/ 또는 settings에 hooks가 설정되어 있는가", "A", CATEGORY),
    ChecklistItem("3.4", "skills 설정", ".claude/skills/ 디렉토리가 존재하는가", "A", CATEGORY),
    ChecklistItem("3.5", "MCP 서버 설정", "MCP 서버 설정(.claude/mcp.json 또는 settings)이 존재하는가", "A", CATEGORY),
    ChecklistItem("3.6", "commands 설정", ".claude/commands/ 디렉토리가 존재하는가", "A", CATEGORY),
    ChecklistItem("3.7", "settings.local.json 존재", ".claude/settings.local.json이 존재하는가", "A", CATEGORY),
    ChecklistItem("3.8", "allowedTools 설정", "settings에 허용 도구가 명시되어 있는가", "B", CATEGORY),
    ChecklistItem("3.9", "deny 패턴 설정", "settings에 금지 패턴이 설정되어 있는가", "B", CATEGORY),
    ChecklistItem("3.10", "환경별 설정 분리", "프로젝트/사용자 설정이 분리되어 있는가", "B", CATEGORY),
    ChecklistItem("3.11", "model 설정", "settings에 model 또는 모델 관련 설정이 있는가", "B", CATEGORY),
]


def _read_json(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8")
        return json.loads(content)
    except (FileNotFoundError, PermissionError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def _read_file(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError, UnicodeDecodeError):
        return None


class AgentConfigCategory(BaseCategory):
    """Analyzes AI agent (Claude Code) configuration."""

    name = CATEGORY
    description = "Claude Code 에이전트 설정(settings, hooks, skills, MCP 등)을 분석합니다."
    weight = 1.0

    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        results: list[ChecklistResult] = []
        claude_dir = repo_path / ".claude"
        settings_path = claude_dir / "settings.json"
        settings = _read_json(settings_path)

        # 3.1 settings.json 존재
        if settings is not None:
            results.append(ChecklistResult(ITEMS[0], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[0], "FAIL", ".claude/settings.json이 없습니다"))

        # 3.2 permissions 설정
        if settings is None:
            results.append(ChecklistResult(ITEMS[1], "NA", "settings.json 없음"))
        elif "permissions" in settings:
            results.append(ChecklistResult(ITEMS[1], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[1], "FAIL", "permissions 설정이 없습니다"))

        # 3.3 hooks 설정
        hooks_dir = claude_dir / "hooks"
        has_hooks_dir = hooks_dir.is_dir() and any(hooks_dir.iterdir()) if hooks_dir.is_dir() else False
        has_hooks_settings = settings is not None and "hooks" in settings
        if has_hooks_dir or has_hooks_settings:
            results.append(ChecklistResult(ITEMS[2], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[2], "FAIL", "hooks 설정이 없습니다"))

        # 3.4 skills 설정
        skills_dir = claude_dir / "skills"
        has_skills = skills_dir.is_dir() and any(skills_dir.iterdir()) if skills_dir.is_dir() else False
        if has_skills:
            results.append(ChecklistResult(ITEMS[3], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[3], "FAIL", ".claude/skills/ 디렉토리가 없습니다"))

        # 3.5 MCP 서버
        mcp_json = claude_dir / "mcp.json"
        has_mcp = mcp_json.exists() or (settings is not None and "mcpServers" in settings)
        if has_mcp:
            results.append(ChecklistResult(ITEMS[4], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[4], "FAIL", "MCP 서버 설정이 없습니다"))

        # 3.6 commands
        commands_dir = claude_dir / "commands"
        has_commands = commands_dir.is_dir() and any(commands_dir.iterdir()) if commands_dir.is_dir() else False
        if has_commands:
            results.append(ChecklistResult(ITEMS[5], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[5], "FAIL", ".claude/commands/ 디렉토리가 없습니다"))

        # 3.7 settings.local.json
        local_settings = claude_dir / "settings.local.json"
        if local_settings.exists():
            results.append(ChecklistResult(ITEMS[6], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[6], "FAIL", "settings.local.json이 없습니다"))

        # 3.8 allowedTools
        if settings is None:
            results.append(ChecklistResult(ITEMS[7], "NA", "settings.json 없음"))
        elif "allowedTools" in settings or any(
            "allowedTools" in str(v) for v in settings.values() if isinstance(v, (dict, list))
        ):
            results.append(ChecklistResult(ITEMS[7], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[7], "FAIL", "allowedTools 설정이 없습니다"))

        # 3.9 deny 패턴
        if settings is None:
            results.append(ChecklistResult(ITEMS[8], "NA", "settings.json 없음"))
        else:
            settings_str = json.dumps(settings)
            if "deny" in settings_str.lower() or "disallowed" in settings_str.lower():
                results.append(ChecklistResult(ITEMS[8], "PASS"))
            else:
                results.append(ChecklistResult(ITEMS[8], "FAIL", "deny/disallowed 패턴이 없습니다"))

        # 3.10 환경별 설정 분리
        has_project = settings is not None
        has_local = local_settings.exists()
        if has_project and has_local:
            results.append(ChecklistResult(ITEMS[9], "PASS"))
        elif has_project:
            results.append(ChecklistResult(ITEMS[9], "FAIL", "settings.local.json이 없어 설정 분리가 안 됨"))
        else:
            results.append(ChecklistResult(ITEMS[9], "NA", "settings.json 없음"))

        # 3.11 model 설정
        if settings is None:
            results.append(ChecklistResult(ITEMS[10], "NA", "settings.json 없음"))
        else:
            settings_str = json.dumps(settings)
            if "model" in settings_str.lower():
                results.append(ChecklistResult(ITEMS[10], "PASS"))
            else:
                results.append(ChecklistResult(ITEMS[10], "FAIL", "model 관련 설정이 없습니다"))

        return results
