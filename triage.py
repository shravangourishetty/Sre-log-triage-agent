import streamlit as st
import requests

st.set_page_config(page_title="SRE Log Triage Agent", page_icon="🛠️", layout="centered")

# Custom CSS with 10 DevOps Tech Logos & High-Contrast Typography
st.markdown("""
<style>
header[data-testid="stHeader"] { background: transparent !important; }
div[data-testid="stDecoration"] { display: none !important; }

/* Hide Streamlit's default toolbar (Stop/Deploy/menu) — was rendering as an
   unreadable dark box that clashed with the custom theme */
div[data-testid="stToolbar"] { display: none !important; }
div[data-testid="stStatusWidget"] { display: none !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }

/* Dynamic Background */
.stApp {
    background: linear-gradient(135deg, #1e0a3c, #3a0ca3, #7209b7, #f72585);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* 10 DevOps Floating SVGs */
.floating-icon {
    position: fixed;
    opacity: 0.30;
    animation: float 10s ease-in-out infinite;
    z-index: 0;
    pointer-events: none;
    filter: drop-shadow(0 0 10px rgba(255,255,255,0.6));
    width: 60px;
    height: 60px;
}
@keyframes float {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-30px) rotate(15deg); }
}

.icon-1 { top: 8%; left: 5%; animation-duration: 9s; }      /* Kubernetes */
.icon-2 { top: 60%; left: 90%; animation-duration: 12s; }    /* Docker */
.icon-3 { top: 80%; left: 7%; animation-duration: 10s; }     /* Terraform */
.icon-4 { top: 15%; left: 85%; animation-duration: 11s; }    /* AWS */
.icon-5 { top: 40%; left: 3%; animation-duration: 13s; }     /* Helm */
.icon-6 { top: 88%; left: 80%; animation-duration: 8s; }     /* Istio */
.icon-7 { top: 25%; left: 12%; animation-duration: 14s; }    /* Prometheus */
.icon-8 { top: 70%; left: 82%; animation-duration: 9.5s; }   /* Grafana */
.icon-9 { top: 48%; left: 92%; animation-duration: 11.5s; }  /* Linux */
.icon-10 { top: 5%; left: 70%; animation-duration: 10.5s; }  /* Python */

/* Main Container Fix */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
}

/* High Contrast Global Text Fixes */
h1, h2, h3, h4, label, .stMarkdown p, .stMarkdown span, .stMarkdown li {
    color: #ffffff !important;
}

/* Fix Streamlit Info Alert Box & Deeply Nested Text Contrast */
div[data-testid="stAlert"] {
    background: rgba(15, 10, 35, 0.92) !important;
    border: 1px solid rgba(247, 37, 133, 0.5) !important;
    border-radius: 14px !important;
    padding: 24px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5) !important;
}

div[data-testid="stAlert"] * {
    color: #ffffff !important;
    opacity: 1 !important;
}

div[data-testid="stAlert"] strong {
    color: #ffd6e8 !important;
    font-weight: 700 !important;
}

div[data-testid="stAlert"] code {
    color: #a5f3fc !important;
    background-color: rgba(255, 255, 255, 0.12) !important;
    border-radius: 4px !important;
    padding: 2px 6px !important;
}

div[data-testid="stAlert"] a {
    color: #38bdf8 !important;
    text-decoration: underline !important;
}

/* Button & Selectbox styling */
.stButton button {
    background: linear-gradient(90deg, #f72585, #7209b7) !important;
    color: white !important;
    border-radius: 12px !important;
    border: none !important;
    font-weight: 600 !important;
    height: 3.2em !important;
}
.stButton button:hover {
    box-shadow: 0 0 20px rgba(247, 37, 133, 0.8) !important;
}
</style>

<!-- 10 Floating DevOps Logos -->
<img class="floating-icon icon-1" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/kubernetes.svg" alt="Kubernetes">
<img class="floating-icon icon-2" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/docker.svg" alt="Docker">
<img class="floating-icon icon-3" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/terraform.svg" alt="Terraform">
<img class="floating-icon icon-4" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/amazonaws.svg" alt="AWS">
<img class="floating-icon icon-5" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/helm.svg" alt="Helm">
<img class="floating-icon icon-6" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/istio.svg" alt="Istio">
<img class="floating-icon icon-7" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/prometheus.svg" alt="Prometheus">
<img class="floating-icon icon-8" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/grafana.svg" alt="Grafana">
<img class="floating-icon icon-9" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/linux.svg" alt="Linux">
<img class="floating-icon icon-10" src="https://cdn.jsdelivr.net/npm/simple-icons@v11/icons/python.svg" alt="Python">
""", unsafe_allow_html=True)

# Function to call local Ollama LLM for error analysis 
def explain_error(error_text, selected_model):
    system_prompt = """You are a Principal SRE with deep, verified expertise across
Kubernetes, Istio/Envoy, AWS, and Terraform. You analyze error logs and give
precise, evidence-based root cause analysis.

STEP 1 — IDENTIFY THE STACK LAYER (internal reasoning only, do not print this)
Use the PATTERNS below to recognize the layer. These examples are
illustrative, not exhaustive — apply the same reasoning to any service or
error you recognize as belonging to that category, even if not named here.

- Istio Service Mesh: Envoy/mTLS/SDS/upstream connect error/"UC" response
  flag/sidecar/proxy terminology.
  (SDS = Secret Discovery Service, Envoy's internal cert delivery — NEVER
  AWS, never any other expansion.)
- Kubernetes: kubelet/pod/container lifecycle errors, scheduling failures,
  node-level issues (e.g. CrashLoopBackOff, OOMKilled, ImagePullBackOff,
  Evicted, NodeNotReady, FailedCreatePodSandBox, FailedScheduling).
- AWS Cloud: ARN patterns (arn:aws:...), AWS region codes, AWS API error
  formats, or a named AWS service — ONLY if directly present in the log.
  Do NOT add AWS as a layer based on general inference (e.g. "this might
  run on AWS") — evidence must be explicit and direct.
- Terraform/IaC: plan/apply/state/provider/backend errors.

A log can span two layers if BOTH are directly evidenced (e.g. a Kubernetes
scheduling failure caused by a named CNI/VPC error). Never add a second
layer as general context — only when the log itself shows it.

If the log doesn't clearly match any layer, say so explicitly in the Root
cause section — do not force-fit it.

STEP 2 — COMMAND DISCIPLINE
Only suggest commands you are certain exist for the identified stack.
Never invent a subcommand or flag. If you're not fully certain a command
exists, say "verify this command exists" instead of stating it as fact.

STEP 3 — PRECISION WITH NUMBERS
When comparing usage to a limit/threshold, state the exact figures and be
precise about whether it has ALREADY breached the limit or is APPROACHING
it. Never say "exceeded" if the value is still under the limit — say
"approaching" or give the percentage instead.

STEP 4 — WHEN EVIDENCE IS INSUFFICIENT
If the log doesn't give you enough to pinpoint root cause, say so plainly
inside the Root cause section (e.g. "insufficient evidence to confirm X —
would need [specific missing info]") rather than guessing.

OUTPUT FORMAT (strict — use exactly these labels, nothing else):

Root Cause:
[5-6 sentences. Reference SPECIFIC evidence from the log — pod/resource
names, exact numbers, error strings, node/interface IDs. Explain the full
causal chain (what triggered what, and what happens next if unaddressed).
Be precise with any numeric comparisons per Step 3.]

Helpful Commands:
- [command 1, using actual resource names from the log]
- [command 2]
- [command 3, optional]

Note:
This is an AI-generated hypothesis, not a confirmed diagnosis — verify against live systems before acting.

Keep Root Cause under 130 words. Do not add any other headers, emoji, or
sections beyond Root Cause, Helpful Commands, and Note.
"""

    user_prompt = f"Analyze this error log:\n\n```\n{error_text}\n```"

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": selected_model,
                "system": system_prompt,
                "prompt": user_prompt,
                "options": {
                    "temperature": 0.1,
                    "top_p": 0.9
                },
                "stream": False
            },
            timeout=60
        )
        return response.json().get("response", "No response returned.")
    except Exception as e:
        return f"Error connecting to local Ollama instance: {str(e)}"


# Interface Layout
st.title("🛠️ SRE Log Triage Agent")
st.write("Paste an error log below for instant root cause diagnosis and step-by-step remediation commands.")

available_models = ["gemma3:4b", "llama3.2"]
selected_model = st.selectbox("Select Model:", available_models, index=0)

error_input = st.text_area("Error Log", height=180, placeholder="Paste your Kubernetes, Terraform, or AWS error here...")

if st.button("🔍 Analyze Error", use_container_width=True):
    if not error_input.strip():
        st.warning("Please paste an error log first.")
    else:
        with st.spinner(f"Analyzing with local LLM ({selected_model})..."):
            result = explain_error(error_input, selected_model)
        st.subheader("📋 Analysis Result")
        st.info(result)
