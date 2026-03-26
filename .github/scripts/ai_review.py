"""AI Code Review — runs in CI to review PR diffs via Claude API.

Checks for security issues, correctness bugs, and architecture violations.
Posts review comments on the PR and exits non-zero if blocking issues found.
"""

import json
import os
import subprocess
import sys

REVIEW_PROMPT = """You are a senior code reviewer for a production FastAPI + Vue 3 CRM application.

## Project Architecture
- Backend: Python 3.11 / FastAPI / async SQLAlchemy 2.0 / asyncpg / PostgreSQL 16
- Frontend: Vue 3 + TypeScript + Vite + Element Plus + Pinia + Tailwind CSS
- Auth: JWT (HS256), roles: admin / regional_manager / bd_fulltime / bd_parttime
- Data isolation: non-admin users filtered by region via `permissions.region_filter()`
- All backend endpoints are async. Database URL uses `postgresql+asyncpg://` scheme.

## Your Review Focus (ONLY flag clear issues, not style preferences)

### BLOCKING (must fix before merge):
1. **Security**: New endpoints missing auth dependencies. Data queries missing region_filter() for non-admin. Hardcoded secrets/credentials. SQL injection vectors.
2. **Correctness**: Wrong HTTP status codes. Missing await on async calls. Type mismatches that would crash at runtime. Broken API contracts (changing response shape).
3. **Data safety**: Missing database transaction handling. Migrations that could lose data.

### NON-BLOCKING (suggest but don't block):
4. Minor improvements, better naming, missing type annotations.

## Rules
- Do NOT flag style issues (formatting, import order) — linters handle that.
- Do NOT flag missing tests — that is tracked separately.
- Do NOT flag issues in files not changed in this diff.
- Be concise. Each comment should be 1-3 sentences max.
- If the diff looks safe, approve it. Most diffs should be approved.

## Output Format
Respond with ONLY valid JSON, no markdown:
{
  "verdict": "approve" | "request_changes",
  "summary": "One sentence overall assessment",
  "comments": [
    {"file": "path/to/file", "line": 42, "body": "Issue description", "blocking": true}
  ]
}

If no issues found, return: {"verdict": "approve", "summary": "LGTM", "comments": []}
"""


def get_diff() -> str:
    result = subprocess.run(
        ["git", "diff", "origin/main...HEAD"],
        capture_output=True, text=True
    )
    return result.stdout


def call_claude(diff: str) -> dict:
    import anthropic

    client = anthropic.Anthropic()

    # Truncate very large diffs to stay within token limits
    if len(diff) > 50000:
        diff = diff[:50000] + "\n... (diff truncated)"

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        messages=[
            {"role": "user", "content": f"{REVIEW_PROMPT}\n\n## Diff to review:\n```diff\n{diff}\n```"}
        ],
    )

    text = response.content[0].text.strip()
    # Handle potential markdown wrapping
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]

    return json.loads(text)


def post_review(review: dict):
    pr_number = os.environ.get("PR_NUMBER")
    repo = os.environ.get("REPO")
    if not pr_number or not repo:
        print("No PR_NUMBER or REPO env var, skipping GitHub comment")
        return

    body = f"## AI Code Review\n\n**Verdict:** {review['verdict']}\n\n{review['summary']}\n\n"
    if review["comments"]:
        body += "### Comments:\n"
        for c in review["comments"]:
            prefix = "**BLOCKING**" if c.get("blocking") else "suggestion"
            body += f"- `{c['file']}:{c.get('line', '?')}` [{prefix}] — {c['body']}\n"

    # Post as PR comment
    subprocess.run(
        ["gh", "pr", "comment", str(pr_number), "--repo", repo, "--body", body],
        check=False,
    )


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY not set, skipping AI review")
        sys.exit(0)

    diff = get_diff()
    if not diff.strip():
        print("No diff to review")
        sys.exit(0)

    print(f"Reviewing diff ({len(diff)} chars)...")

    try:
        review = call_claude(diff)
    except Exception as e:
        print(f"AI review failed (non-blocking): {e}")
        sys.exit(0)  # Don't block merge if AI review itself fails

    print(f"Verdict: {review['verdict']}")
    print(f"Summary: {review['summary']}")

    if review["comments"]:
        print(f"\n{len(review['comments'])} comments:")
        for c in review["comments"]:
            print(f"  - {c['file']}:{c.get('line', '?')} — {c['body']}")

    post_review(review)

    blocking = [c for c in review.get("comments", []) if c.get("blocking")]
    if review["verdict"] == "request_changes" and blocking:
        print(f"\n{len(blocking)} blocking issue(s) found. Failing CI.")
        sys.exit(1)

    print("\nAI review passed.")


if __name__ == "__main__":
    main()
