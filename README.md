# Issue Triage

A small offline Python command-line tool for shortlisting open-source issues.
It reads a local JSON list and puts `good first issue` ahead of `help wanted`.
The sample data is fictional. The tool makes no network requests.

```sh
python3 issue_triage.py sample_issues.json
python3 issue_triage.py sample_issues.json --label "help wanted" --limit 1
```

Created for the MLH Open Source Week challenge with GitHub Copilot Free
generating the core CLI and assistant help with the examples and testing.
