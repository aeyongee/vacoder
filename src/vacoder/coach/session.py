"""Interactive coaching session manager."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from vacoder.coach import llm_coach, rule_coach
from vacoder.core.scanner import scan
from vacoder.core.scorer import ScanReport

console = Console()


def _ask_user_info() -> dict[str, str]:
    """Ask user about their project context."""
    console.print()
    console.print(Panel("바코더에 오신 걸 환영합니다! 몇 가지 질문으로 시작하겠습니다.", title="🎯 바코더 코칭"))
    console.print()

    info: dict[str, str] = {}

    goal = Prompt.ask(
        "[bold]프로젝트에서 AI 에이전트를 어떤 용도로 사용하고 싶으신가요?[/]",
        default="코드 작성 및 리뷰",
    )
    info["목표"] = goal

    tool = Prompt.ask(
        "[bold]주로 사용하는 AI 도구는?[/]",
        choices=["Claude Code", "Cursor", "GitHub Copilot", "기타"],
        default="Claude Code",
    )
    info["도구"] = tool

    stack = Prompt.ask(
        "[bold]프로젝트 기술 스택은?[/]",
        default="",
    )
    if stack:
        info["스택"] = stack

    return info


def _display_report(report: ScanReport, repo_path: Path) -> None:
    """Display scan results summary."""
    from vacoder.cli import STATUS_ICONS

    console.print()
    console.print(f"[bold]📊 분석 완료[/] — {repo_path}")
    console.print()

    for cs in report.categories:
        if cs.score >= 80:
            color = "green"
        elif cs.score >= 50:
            color = "yellow"
        else:
            color = "red"
        bar_filled = int(cs.score / 5)
        bar_empty = 20 - bar_filled
        bar = f"[{color}]{'█' * bar_filled}[/][dim]{'░' * bar_empty}[/]"
        console.print(f"  {cs.name:20s} {bar} [{color}]{cs.score:5.1f}점[/]")

    console.print()
    score = report.overall_score
    color = "green" if score >= 80 else "yellow" if score >= 50 else "red"
    console.print(f"  [bold]전체 점수: [{color}]{score}점[/][/]")
    console.print()


def _run_rule_coaching(report: ScanReport) -> None:
    """Run rule-based coaching for failed items."""
    guides = rule_coach.get_failed_coaching(report.results)
    if not guides:
        console.print("[green]모든 항목을 통과했습니다! 훌륭합니다.[/]")
        return

    console.print(f"\n[bold]📋 {len(guides)}개 개선 항목이 있습니다.[/]\n")

    for i, g in enumerate(guides, 1):
        console.print(Panel(
            f"[dim]{g['id']}[/] {g['name']}\n\n{g['guide']}",
            title=f"[bold]{i}. {g['title']}[/]",
            border_style="yellow",
        ))

        if i < len(guides):
            if not Confirm.ask("다음 항목을 볼까요?", default=True):
                break


def _run_llm_coaching(report: ScanReport, user_info: dict[str, str]) -> None:
    """Run LLM-based interactive coaching."""
    coach = llm_coach.LLMCoach(report, user_info)

    console.print("\n[bold]🤖 AI 코칭을 시작합니다...[/]\n")

    try:
        response = coach.start()
        console.print(Markdown(response))
    except Exception as e:
        console.print(f"[red]LLM 연결 실패: {e}[/]")
        console.print("[yellow]규칙 기반 코칭으로 전환합니다.[/]")
        _run_rule_coaching(report)
        return

    while True:
        console.print()
        user_input = Prompt.ask(
            "[bold]질문이 있으시면 입력하세요[/] ([dim]'q' 입력 시 종료[/])",
            default="q",
        )

        if user_input.lower() in ("q", "quit", "exit", "종료"):
            break

        try:
            response = coach.chat(user_input)
            console.print()
            console.print(Markdown(response))
        except Exception as e:
            console.print(f"[red]오류: {e}[/]")
            break

    console.print("\n[dim]코칭 세션을 종료합니다.[/]")


def run_interactive(repo_path: Path) -> None:
    """Run the full interactive coaching flow."""
    # Phase 1: User context
    user_info = _ask_user_info()

    # Phase 2: Auto-analysis
    console.print("\n[bold]🔍 레포지토리를 분석하고 있습니다...[/]")
    report = scan(repo_path)

    # Phase 3: Results summary
    _display_report(report, repo_path)

    # Phase 4: Coaching
    if llm_coach.is_available():
        use_llm = Confirm.ask(
            "AI 코칭을 사용하시겠습니까? (Claude API 사용)",
            default=True,
        )
        if use_llm:
            _run_llm_coaching(report, user_info)
        else:
            _run_rule_coaching(report)
    else:
        console.print("[dim]ANTHROPIC_API_KEY가 설정되지 않아 규칙 기반 코칭을 사용합니다.[/]")
        _run_rule_coaching(report)

    # Phase 5: File generation offer
    _offer_file_generation(report, repo_path)


def _offer_file_generation(report: ScanReport, repo_path: Path) -> None:
    """Offer to generate missing configuration files."""
    from vacoder.generators.claude_md import can_generate as can_gen_claude_md
    from vacoder.generators.claude_md import generate as gen_claude_md
    from vacoder.generators.hooks import can_generate as can_gen_hooks
    from vacoder.generators.hooks import generate as gen_hooks
    from vacoder.generators.settings import can_generate as can_gen_settings
    from vacoder.generators.settings import generate as gen_settings

    generators = []
    if can_gen_claude_md(report, repo_path):
        generators.append(("CLAUDE.md", gen_claude_md))
    if can_gen_settings(report, repo_path):
        generators.append((".claude/settings.json", gen_settings))
    if can_gen_hooks(report, repo_path):
        generators.append((".claude/hooks/", gen_hooks))

    if not generators:
        return

    console.print(f"\n[bold]📝 {len(generators)}개 파일을 생성할 수 있습니다.[/]\n")

    for name, gen_fn in generators:
        if Confirm.ask(f"  {name}을(를) 생성할까요?", default=True):
            try:
                gen_fn(report, repo_path)
                console.print(f"  [green]✓ {name} 생성 완료[/]")
            except Exception as e:
                console.print(f"  [red]✗ {name} 생성 실패: {e}[/]")

    console.print()
