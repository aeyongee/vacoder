# vacoder (바코더)

레포지토리의 **바이브 코딩 준비도**를 분석하고, AI 에이전트(Claude Code)를 더 효과적으로 활용할 수 있도록 코칭해주는 CLI 도구입니다.

## 설치

```bash
pip install git+https://github.com/aeyongee/vacoder.git
```

LLM 코칭 기능(Claude API)을 사용하려면:

```bash
pip install "vacoder[llm] @ git+https://github.com/aeyongee/vacoder.git"
```

## 사용법

### 빠른 분석 (비대화형)

```bash
# 현재 디렉토리 분석
vacoder . scan

# 특정 경로 분석
vacoder /path/to/repo scan

# JSON 출력
vacoder . scan --json
```

### 대화형 코칭

```bash
vacoder .
```

대화형 모드에서는:
1. 프로젝트 목표/스택에 대한 간단한 질문
2. 자동 분석 실행
3. 결과 요약 및 점수 표시
4. AI 코칭 (Claude API 키가 있으면 LLM, 없으면 규칙 기반)
5. 필요한 설정 파일 자동 생성 제안

## 분석 카테고리 (51개 체크리스트)

| 카테고리 | 항목 수 | 주요 검사 내용 |
|----------|---------|---------------|
| 프로젝트 컨텍스트 | 12 | CLAUDE.md, AGENTS.md, .claudeignore |
| 코드 품질 가드레일 | 12 | 린터, 포매터, CI/CD, pre-commit |
| AI 에이전트 설정 | 11 | settings.json, hooks, MCP, skills |
| 레포 구조 | 8 | .gitignore, 모듈화, 네이밍 일관성 |
| 문서화 | 8 | README, API 문서, 타입 정의, docstring |

## 파일 생성 기능

분석 결과를 바탕으로 다음 파일을 자동 생성할 수 있습니다 (사용자 확인 후):

- `CLAUDE.md` — 프로젝트 스택/빌드 명령 기반 템플릿
- `.claude/settings.json` — 권장 permissions + hooks 설정
- `.claude/hooks/` — pre-tool-use, post-tool-use 스크립트

## 요구사항

- Python 3.11+
- Claude API 키 (LLM 코칭 사용 시, 선택사항)

## 라이선스

MIT
