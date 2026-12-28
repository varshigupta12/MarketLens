# MarketLens AI
**Project 3A · Canonical · Enterprise Linux competitive intelligence**

## Linux quick start

Use Python 3.12 (tested), a browser and internet for the initial package install. On Ubuntu, install python3-venv if your installation lacks venv.

    bash run.sh

Visit http://127.0.0.1:8501 on the same computer. Stop with Ctrl+C.
To run the tests after installation use `.venv/bin/python -m unittest -v`.
The script creates an isolated project environment and installs pinned direct dependencies. No account is needed for the default workflow.

1. Choose **Verify vendor pages** for a live check or **Saved evidence** for an offline replay.
2. Discover competitors. Check the three candidates, then approve or start over.
3. Inspect the comparison, source excerpts and run log. Missing evidence is withheld. A source match is a text check, not proof of current entitlements.
4. Approve local export. Choose Markdown, JSON evidence or printable HTML. No report is emailed or posted.

## Open research for other companies

Install [Ollama for Linux](https://ollama.com/download/linux) and start its local service. Run `ollama pull qwen2.5:7b` once. The model download takes several GB. Set OLLAMA_MODEL to another installed schema-capable model if needed. The service must listen on 127.0.0.1:11434. Select **Open research** and enter a public company and segment. Start with a precise segment, e.g. Canonical and enterprise Linux server subscriptions. This route uses LangChain structured output for discovery and extraction. Free DDGS search is the default and can be rate-limited or blocked. Queries go to third parties. Keep internal names, private pricing and confidential information out of inputs.

Optional search account setup (Open research only)

* Create a key at https://app.tavily.com or https://dashboard.exa.ai and check your quota and billing settings first.
* In Bash, run `read -rs -p "Tavily key " TAVILY_API_KEY`, then `export TAVILY_API_KEY` and `bash run.sh` in the same terminal. Substitute EXA_API_KEY for Exa. Tavily takes precedence. Never commit secrets. Unset the variable to return to free search.
* A normal open run sends one discovery query and nine follow-ups, with one retry per failed search. The local model receives public snippets. It can misattribute excerpts. Check the source URLs before using them. Open research is experimental and tested with mocks only.

## Design and limits

engine.py defines LangChain tools, specialist nodes and a LangGraph orchestrator. app.py owns the single-session UI and both interrupt/resume decisions. report.py renders escaped HTML. evidence.json contains limited source excerpts, match phrases, editorial summaries and buyer questions from 28 December 2026. Only allowlisted pages are fetched in verification mode. Inspect and update the phrases and claims together after product changes. Verification checks known facts and does not scan for every new announcement. The commercial support screen favors vendors with detailed source coverage. A low score is not evidence of absent capabilities. Prices are examples in their original units.

Keep this app on localhost. Session checkpoints are held in RAM and lost on restart or session reset. No API keys belong in screenshots or submission files.

## Workflow

```mermaid
flowchart LR
  A[Discover competitors] --> B{Review shortlist}
  B -->|Restart| A
  B -->|Approve| C[Collect evidence]
  C --> D[Check claims and flag gaps]
  D --> E[Compile briefing]
  E --> F{Review report}
  F -->|Approve| G[Download locally]
  F -->|Restart| A
```

For a reproducible example, choose **Saved evidence** to compare Red Hat, SUSE and Oracle. Inspect the pricing terms and dated news in each profile, then open the Evidence tab to review the underlying excerpts.
