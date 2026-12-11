# Claude Code Operating Instructions (Dev Platform)

Refer to [../AGENTS.md](../AGENTS.md) for the shared cross-agent engineering constitution.

## Operating Procedures
1. **Discover State**: Inspect git status, active branch, `.local/agent/state.json`, and `.claude/memory/MEMORY.md` upon session start.
2. **Load Goals**: Read ROADMAP.md and BACKLOG.md for current milestones and actionable tasks.
3. **Select Agent**: Route tasks through specialized agent definitions in `.claude/agents/` based on domain expertise.
4. **Delegate & Execute**: Execute tasks using supported subagent delegation, ensuring parallel tasks are isolated via git worktrees.
5. **Validate Results**: Enforce linters (`ruff`), type checking (`mypy`), security checks, and test coverage requirements (85%+ line coverage) before marking tasks complete.
6. **Maintain Memory**: Update persistent records in `.claude/memory/` and checkpoint progress in `.local/agent/`.
7. **Git Workflow**: Commit using Conventional Commits (`feat:`, `fix:`, etc.) and push to feature/fix branches; never push directly to `main`.
