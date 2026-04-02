"""CLI entry point for vacoder."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from vacoder.core.scanner import scan

app = typer.Typer(
    name="vacoder",
    help="바이브 코딩 준비도 분석기",
    invoke_without_command=True,
)
console = Console()

STATUS_ICONS = {"PASS": "[green]✓[/]", "FAIL": "[red]✗[/]", "NA": "[dim]—[/]"}


@app.callback()
def main(
    ctx: typer.Context,
    path: Path = typer.Argument(
        ".", help="분석할 레포지토리 경로", exists=True, file_okay=False
    ),
) -> None:
    """바코더 — 바이브 코딩 준비도 분석기.

    서브커맨드 없이 실행하면 대화형 코칭 모드로 시작합니다.
    """
    ctx.ensure_object(dict)
    ctx.obj["path"] = path.resolve()

    if ctx.invoked_subcommand is None:
        from vacoder.coach.session import run_interactive

        run_interactive(ctx.obj["path"])


@app.command("scan")
def scan_cmd(
    ctx: typer.Context,
    output_json: bool = typer.Option(False, "--json", help="JSON 형식으로 출력"),
) -> None:
    """레포지토리의 바이브 코딩 준비도를 분석합니다 (비대화형)."""
    repo_path = ctx.obj["path"]
    report = scan(repo_path)

    if output_json:
        data = {
            "overall_score": report.overall_score,
            "categories": [
                {
                    "name": cs.name,
                    "score": cs.score,
                    "passed": cs.passed,
                    "failed": cs.failed,
                    "na": cs.na,
                }
                for cs in report.categories
            ],
            "results": [
                {
                    "id": r.item.id,
                    "name": r.item.name,
                    "status": r.status,
                    "detail": r.detail,
                    "tier": r.item.tier,
                }
                for r in report.results
            ],
        }
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    # Rich table output
    console.print()
    console.print(f"[bold]📊 바코더 분석 결과[/] — {repo_path}")
    console.print()

    for cs in report.categories:
        table = Table(
            title=f"{cs.name} ({cs.score}점)",
            show_header=True,
            header_style="bold",
        )
        table.add_column("ID", width=5)
        table.add_column("항목", min_width=20)
        table.add_column("상태", width=4, justify="center")
        table.add_column("상세", min_width=20)

        cat_results = [r for r in report.results if r.item.category == cs.name]
        for r in cat_results:
            table.add_row(
                r.item.id,
                r.item.name,
                STATUS_ICONS[r.status],
                r.detail or "",
            )

        console.print(table)
        console.print()

    # Overall score
    score = report.overall_score
    if score >= 80:
        color = "green"
    elif score >= 50:
        color = "yellow"
    else:
        color = "red"

    console.print(f"[bold]전체 점수: [{color}]{score}점[/][/]")
    console.print()
