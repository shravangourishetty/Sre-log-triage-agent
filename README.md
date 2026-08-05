# 🛠️ SRE Log Triage Agent

A local, zero-cost AI agent that explains infrastructure errors (Kubernetes, Istio, AWS, Terraform) in plain English, identifies root cause, and suggests real diagnostic commands — powered entirely by an open-weight LLM running on-device via Ollama. No API keys, no cloud bill, no data leaving the machine.

Built as a hands-on project to understand not just how to call a local LLM, but how to make one *reliable* enough to trust for real infrastructure triage — including the failures found along the way.

## Why this exists

As an SRE, cryptic errors show up constantly — `CrashLoopBackOff`, Istio TLS handshake failures, AWS CNI IP exhaustion, Terraform state errors. This tool takes raw error/log text and returns:

- **Root Cause** — the causal chain, grounded in the specific evidence in the log
- **Helpful Commands** — real, verified CLI commands to confirm the hypothesis
- A standing disclaimer that this is a hypothesis, not a confirmed diagnosis

Everything runs locally via [Ollama](https://ollama.com), using small open-weight models (Gemma 3, Llama 3.2).

## Demo

SRE Log Triage Agent screenshot
<img width="2545" height="1762" alt="image" src="https://github.com/user-attachments/assets/b4c33b0d-f7b6-4ad2-93b3-4ba7ba556d4b" />



## Architecture

```
 You paste error   →   Local LLM (Ollama)   →   Root Cause + Commands
 (Streamlit UI)         Gemma 3 / Llama 3.2       rendered in browser
```

| Layer | Tool |
|---|---|
| UI | Streamlit |
| Inference runtime | Ollama |
| Models | Gemma 3 (4B, Google), Llama 3.2 (Meta) — swappable via dropdown |
| Language | Python |
| Cost | $0 |

## Setup

**Prerequisites:** macOS/Linux/WSL, Python 3.9+, [Ollama](https://ollama.com) installed.

```bash
# 1. Pull the models
ollama pull gemma3:4b
ollama pull llama3.2

# 2. Clone this repo
git clone https://github.com/<your-username>/sre-log-triage-agent.git
cd sre-log-triage-agent

# 3. Install dependencies
pip3 install -r requirements.txt

# 4. Run
python3 -m streamlit run triage.py
```

Open the browser tab (usually `http://localhost:8501`), select a model, paste an error, click **Analyze Error**.

## The interesting part: this is a guardrail-hardened prompt, not a naive one

Early versions of this project used a simple "explain this error" prompt. Testing it against real infrastructure errors surfaced concrete failure modes — documented here rather than hidden, because understanding *why* an LLM fails is more valuable than pretending it doesn't:

| Failure found | Root cause | Fix applied |
|---|---|---|
| Model expanded "SDS" (Istio's Secret Discovery Service) as an AWS concept, then suggested `aws sts get-secret` | Statistical prior toward the more common meaning of "SDS," despite explicit correction | Explicit pattern table separating stack signals, with SDS's correct meaning hardcoded |
| Model invented `istioctl proxy-diag` — a command that doesn't exist | Naming a fake command as a "don't do this" example backfired — mentioning it at all made the model more likely to reproduce it | Removed negative examples entirely; system prompt now only lists real, allowed commands |
| Model suggested `ping` against an internal Envoy proxy component | No constraint on tool-to-layer matching | Constrained command suggestions to the identified stack layer only |
| Model said a memory limit was "exceeded" when usage (891Mi) was actually just approaching the limit (900Mi) | No precision requirement on numeric comparisons | Added an explicit rule: never say "exceeded" unless the value has genuinely crossed the threshold — say "approaching" or give the percentage instead |

This is the real value of the project: not "I called an LLM," but "I identified where a small local model's guesses fail, and built a prompt structure that constrains it toward evidence-based reasoning instead of confident invention."

## Known limitations

- Small local models (3-4B parameters) will still occasionally hallucinate despite explicit guardrails — prompting reduces but does not eliminate this. See failure table above.
- No automated validation layer yet — output is not cross-checked against a real command allowlist programmatically (see Roadmap).
- Model has no live access to the actual cluster — it reasons only from the pasted log text, not real-time state.

## Roadmap

- [ ] **Retrieval grounding (RAG-lite):** search a local folder of personal SRE notes/past incidents before calling the LLM, so answers are grounded in real operational history, not just general model knowledge
- [ ] **Command validation layer:** programmatically check suggested commands against a known-good allowlist before displaying them

## License

Code is released under the MIT License — see [LICENSE](LICENSE).

Note: Gemma 3 and Llama 3.2 are subject to their own respective licenses (Google's Gemma license, Meta's Llama license), separate from this repo's license.
