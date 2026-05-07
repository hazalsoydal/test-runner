"""
app.py — QA Runner: Gerçek pytest çalıştıran Streamlit UI
Çalıştır:  streamlit run app.py
"""

import time
from pathlib import Path
from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database import (
    init_db, fetch_sessions, fetch_runs, fetch_stats,
    fetch_tool_list, clear_all,
)
from runner import (run_pytest_file, run_pytest_folder,
                    save_uploaded_file, save_uploaded_zip,
                    stream_pytest, smart_stream, is_plain_script,
                    has_any_test_files, RunResult)

# ── Init ──────────────────────────────────────────────────────────────────────
init_db()
st.set_page_config(
    page_title="QA Runner",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ── Live log runner ───────────────────────────────────────────────────────────
def _run_with_live_log(target, label: str) -> RunResult:
    """
    Auto-detects plain script vs pytest, runs it, shows live terminal output.
    Returns the final RunResult.
    """
    from pathlib import Path as _Path
    target = _Path(target)

    # Show mode badge
    if target.is_file() and is_plain_script(target):
        st.markdown("### 🐍 Running script…")
        mode_note = "plain `python` script"
    elif target.is_dir() and not has_any_test_files(target):
        st.markdown("### 🐍 Running script…")
        mode_note = "plain `python` script"
    else:
        st.markdown("### ⚡ Running pytest…")
        mode_note = "pytest"

    st.caption(f"Mode: {mode_note}")

    log_box  = st.empty()
    lines    = []
    result   = None
    import re
    ansi_re  = re.compile(r"\x1b\[[0-9;]*m")

    for item in smart_stream(target):
        if isinstance(item, str):
            clean = ansi_re.sub("", item)
            if " PASSED" in clean:
                lines.append(f'<span style="color:#4ade80">{clean}</span>')
            elif " FAILED" in clean or " ERROR" in clean:
                lines.append(f'<span style="color:#f87171">{clean}</span>')
            elif clean.startswith("FAILED") or clean.startswith("ERROR"):
                lines.append(f'<span style="color:#f87171">{clean}</span>')
            elif clean.startswith("="):
                lines.append(f'<span style="color:#94a3b8">{clean}</span>')
            else:
                lines.append(clean)

            log_box.markdown(
                '<div style="background:#0a0a0a;color:#d4d4d4;padding:14px;'
                'border-radius:8px;font-family:\'IBM Plex Mono\',monospace;'
                'font-size:12px;white-space:pre-wrap;line-height:1.7;'
                'border:1px solid #27272a;max-height:480px;overflow-y:auto;">'
                + "\n".join(lines) + '</div>',
                unsafe_allow_html=True,
            )
        else:
            result = item

    if result:
        icon  = "✅" if result.failed == 0 and result.errors == 0 else "❌"
        color = "#4ade80" if result.failed == 0 and result.errors == 0 else "#f87171"
        log_box.markdown(
            f'<p style="font-size:13px;font-family:\'IBM Plex Mono\',monospace;'
            f'color:{color}">{icon} Done — {result.passed} passed, '
            f'{result.failed} failed, {result.errors} errors '
            f'in {result.duration_s}s</p>',
            unsafe_allow_html=True,
        )
    return result

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

/* ── Palette ──────────────────────────────────────────────
   Pink Orchid  #cdb4db  — top bar
   Pastel Petal #ffc8dd  — sidebar
   Blush Pop    #ffafcc  — upload area / cards
   Icy Blue     #bde0fe  — buttons
   Sky Blue     #a2d2ff  — dropdowns / inputs
──────────────────────────────────────────────────────── */

html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; color: #3b1f2b; }
code, pre, .mono { font-family: 'IBM Plex Mono', monospace; }

/* Top header bar */
[data-testid="stHeader"] { background: #cdb4db !important; }
            
h1 {
    font-size: 4rem !important;
}

/* info texts */          
.stAlert p {
    color: #ffffff !important;
}

.stAlert {
    color: #ffffff !important;
}
        

/* Sidebar */
[data-testid="stSidebar"] { background: #ffc8dd !important; }
[data-testid="stSidebar"] * { color: #3b1f2b !important; }

/* Main background */
[data-testid="stAppViewContainer"] { background: #c983b4; }
[data-testid="block-container"] { background: #c983b4; }

/* File uploader drag & drop area */
[data-testid="stFileUploader"] {
    background: #ffafcc !important;
    border: 2px dashed #cdb4db !important;
    border-radius: 12px !important;
}
[data-testid="stFileUploader"] * { color: #3b1f2b !important; }
[data-testid="stFileUploaderDropzone"] { background: #ffafcc !important; }

/* Buttons */
[data-testid="stButton"] > button {
    background: #bde0fe !important;
    color: #1a3a5c !important;
    border: 1.5px solid #a2d2ff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
[data-testid="stButton"] > button:hover {
    background: #a2d2ff !important;
    border-color: #7bb8f0 !important;
}
/* Primary button */
[data-testid="stButton"] > button[kind="primary"] {
    background: #a2d2ff !important;
    color: #0c2d4a !important;
    border-color: #7bb8f0 !important;
}
[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #7bb8f0 !important;
}

[data-testid="stBaseButton-secondary"] {
    background: #bde0fe !important;
    color: #1a3a5c !important;
    border: 1.5px solid #a2d2ff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
             
/* Selectbox / dropdown */
[data-testid="stSelectbox"] > div > div {
    background: #a2d2ff !important;
    border: 1.5px solid #bde0fe !important;
    border-radius: 8px !important;
    color: #0c2d4a !important;
}
            
            

/* Radio buttons */
[data-testid="stRadio"] label { color: #3b1f2b !important; }

/* Expander */
[data-testid="stExpander"] {
    background: #ffc8dd !important;
    border: 1px solid #cdb4db !important;
    border-radius: 10px !important;
}
            
[data-testid="stBaseButton-elementToolbar"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: #ffc8dd !important;
    border: 1.5px solid #cdb4db !important;
    border-radius: 10px !important;
    padding: 14px !important;
}
[data-testid="metric-container"] * { color: #3b1f2b !important; }

/* Tabs */
[data-testid="stTabs"] button { color: #3b1f2b !important; }
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #3b1f2b !important;
    border-bottom: 2px solid #cdb4db !important;
}

/* Dividers */
hr { border-color: #cdb4db !important; }

/* status badges */
.s-passed  { background:#d1fae5;color:#065f46;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600;font-family:'IBM Plex Mono',monospace; }
.s-failed  { background:#fee2e2;color:#991b1b;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600;font-family:'IBM Plex Mono',monospace; }
.s-error   { background:#ffedd5;color:#9a3412;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600;font-family:'IBM Plex Mono',monospace; }
.s-skipped { background:#ede9fe;color:#4c1d95;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600;font-family:'IBM Plex Mono',monospace; }

/* tool badges */
.t-selenium  { background:#bde0fe;color:#1a3a5c;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600; }
.t-appium    { background:#cdb4db;color:#3b1f2b;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600; }
.t-pytest    { background:#a2d2ff;color:#0c2d4a;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600; }
.t-playwright{ background:#ffafcc;color:#3b1f2b;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600; }
.t-api       { background:#ffc8dd;color:#3b1f2b;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600; }

/* log block */
.log-block { background:#1a0a10;color:#f8d7e3;padding:14px;border-radius:8px;
             font-family:'IBM Plex Mono',monospace;font-size:12px;
             white-space:pre-wrap;line-height:1.6;border:1px solid #cdb4db;
             max-height:320px;overflow-y:auto; }
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## QA Runner")
    st.markdown("*Testini daha kolay çalıştırman için!!*")
    st.divider()

    # ── Upload & Run ─────────────────────────────────────────────────────
    st.markdown("### 📂 Upload Test File")

    upload_mode = st.radio(
        "Upload type",
        ["Single .py file", "ZIP (POM / multi-file)"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if upload_mode == "Single .py file":
        uploaded = st.file_uploader(
            "Drop a pytest `.py` file",
            type=["py"],
            label_visibility="collapsed",
        )
        if uploaded:
            st.success(f"Loaded: `{uploaded.name}`")
            st.caption(f"{len(uploaded.getvalue()):,} bytes")
            if st.button("▶ Run pytest", type="primary", width="stretch"):
                file_path = save_uploaded_file(uploaded.getvalue(), uploaded.name)
                result = _run_with_live_log(file_path, uploaded.name)
                st.session_state["last_result"] = result
                st.rerun()

    else:  # ZIP mode
        uploaded_zip = st.file_uploader(
            "Drop your project `.zip`",
            type=["zip"],
            label_visibility="collapsed",
        )
        if uploaded_zip:
            zip_bytes = uploaded_zip.getvalue()
            st.success(f"Loaded: `{uploaded_zip.name}`")
            st.caption(f"{len(zip_bytes):,} bytes")

            # Show folder structure preview
            import zipfile, io
            try:
                with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                    names = [n for n in zf.namelist() if n.endswith(".py")][:12]
                with st.expander(f"📁 {len(names)} .py files inside"):
                    for n in names:
                        st.code(n, language=None)
                    if len(names) == 12:
                        st.caption("… and more")
            except Exception:
                pass

            if st.button("▶ Run pytest (ZIP)", type="primary", width="stretch"):
                with st.spinner("Extracting ZIP…"):
                    folder_path, py_files = save_uploaded_zip(zip_bytes, uploaded_zip.name)
                result = _run_with_live_log(folder_path, folder_path.name + "/")
                st.session_state["last_result"] = result
                st.rerun()



    st.divider()

    # ── Filters ──────────────────────────────────────────────────────────
    st.markdown("### 🔍 History Filters")
    tools       = ["All"] + fetch_tool_list()
    tool_filter = st.selectbox("Tool", tools)
    status_filter = st.selectbox("Status", ["All","PASSED","FAILED","ERROR","SKIPPED"])

    st.divider()

    # ── Danger zone ──────────────────────────────────────────────────────
    with st.expander("⚠️ Danger Zone"):
        st.warning("Deletes all sessions and test records.")
        if st.button("🗑 Clear All Data", width="stretch"):
            clear_all()
            st.session_state.pop("last_result", None)
            st.error("Cleared.")
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ════════════════════════════════════════════════════════════════════════════
st.markdown("# QA Runner")

# ── Re-run handler (triggered from History tab) ──────────────────────────────
if "rerun_target" in st.session_state:
    target_path = Path(st.session_state.pop("rerun_target"))
    result = _run_with_live_log(target_path, target_path.name)
    st.session_state["last_result"] = result
    st.rerun()

tabs = st.tabs(["📊 Dashboard", "🟢 Last Run", "📋 History", "📖 How It Works"])

# ────────────────────────────────────────────────────────────────────────────
# Tab 1 — Dashboard
# ────────────────────────────────────────────────────────────────────────────
with tabs[0]:
    stats    = fetch_stats(tool_filter)
    sessions = fetch_sessions(limit=100)

    if stats["total"] == 0:
        st.info(" Upload a test file from the sidebar and click **Run pytest** to get started.")
        st.markdown("Or try one of the **Run Example Tests** to see the system in action.")
    else:
        # KPI row
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Tests",   stats["total"])
        c2.metric("✅ Passed",     stats["passed"])
        c3.metric("❌ Failed",     stats["failed"])
        c4.metric("⚠️ Errors",    stats["errors"])
        c5.metric("Pass Rate",     f"{stats['pass_rate']}%",
                  delta=f"{stats['pass_rate'] - 80:.1f}% vs 80% goal",
                  delta_color="normal")

        st.divider()
        ch1, ch2, ch3 = st.columns(3)

        # Donut
        with ch1:
            st.markdown("##### Overall")
            fig = go.Figure(go.Pie(
                labels=["Passed","Failed","Error"],
                values=[stats["passed"], stats["failed"], stats["errors"]],
                hole=0.62,
                marker_colors=["#4ade80","#f87171","#fb923c"],
                textinfo="percent",
            ))
            fig.update_layout(
                height=220, margin=dict(t=0,b=0,l=0,r=0),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#94a3b8", showlegend=True,
                legend=dict(orientation="h", y=-0.15, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig, width="stretch")

        # Sessions bar — last 10
        with ch2:
            st.markdown("##### Last 10 Sessions")
            if sessions:
                df_s = pd.DataFrame(sessions[:10][::-1])
                fig2 = go.Figure()
                fig2.add_bar(x=df_s["started_at"].str[-8:],
                             y=df_s["passed"],  name="Passed",  marker_color="#4ade80")
                fig2.add_bar(x=df_s["started_at"].str[-8:],
                             y=df_s["failed"],  name="Failed",  marker_color="#f87171")
                fig2.add_bar(x=df_s["started_at"].str[-8:],
                             y=df_s["errors"],  name="Error",   marker_color="#fb923c")
                fig2.update_layout(
                    barmode="stack", height=220,
                    margin=dict(t=0,b=0,l=0,r=0),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8",
                    xaxis=dict(showticklabels=True, tickfont=dict(size=9)),
                    legend=dict(orientation="h", y=-0.3, xanchor="center", x=0.5),
                )
                st.plotly_chart(fig2, width="stretch")

        # Pass rate trend
        with ch3:
            st.markdown("##### Pass Rate Trend")
            if len(sessions) >= 2:
                df_t = pd.DataFrame(sessions[::-1])
                df_t["pass_rate"] = (df_t["passed"] / df_t["total"].clip(lower=1) * 100).round(1)
                fig3 = px.line(df_t, x="started_at", y="pass_rate",
                               markers=True, color_discrete_sequence=["#4ade80"])
                fig3.add_hline(y=80, line_dash="dash", line_color="#64748b",
                               annotation_text="80% goal")
                fig3.update_layout(
                    height=220, margin=dict(t=0,b=0,l=0,r=0),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8", yaxis_range=[0,105],
                    xaxis=dict(showticklabels=False),
                )
                st.plotly_chart(fig3, width="stretch")
            else:
                st.caption("Run at least 2 sessions to see trend.")

        # Sessions table
        st.divider()
        st.markdown("##### Session History")
        if sessions:
            df_ses = pd.DataFrame(sessions)
            df_ses["pass_rate"] = (
                df_ses["passed"] / df_ses["total"].clip(lower=1) * 100
            ).round(1).astype(str) + "%"
            df_ses["duration_s"] = df_ses["duration_s"].round(2).astype(str) + "s"
            st.dataframe(
                df_ses[["id","file_name","started_at","total",
                         "passed","failed","errors","duration_s","pass_rate"]],
                width="stretch", height=280,
            )


# ────────────────────────────────────────────────────────────────────────────
# Tab 2 — Last Run
# ────────────────────────────────────────────────────────────────────────────
with tabs[1]:
    result = st.session_state.get("last_result")

    if result is None:
        st.info("No run yet in this session. Upload a file and click **Run pytest**.")
    else:
        # Header
        st.markdown(f"### `{result.file_name}`")
        col_a, col_b, col_c, col_d = st.columns(4)
        col_a.metric("Total",   result.total)
        col_b.metric("Passed",  result.passed)
        col_c.metric("Failed",  result.failed)
        col_d.metric("Duration",f"{result.duration_s}s")

        if result.error_msg:
            st.error("**pytest error:**\n" + result.error_msg)
        else:
            st.progress(result.pass_rate / 100,
                        text=f"Pass rate: {result.pass_rate}%")

        st.divider()

        # Individual test results
        for t in result.tests:
            status_class = {
                "PASSED":"s-passed","FAILED":"s-failed",
                "ERROR":"s-error","SKIPPED":"s-skipped",
            }.get(t.status, "s-skipped")

            with st.expander(
                f"{'✅' if t.status=='PASSED' else '❌'} `{t.test_name}`  "
                f"— {t.duration_s}s",
                expanded=(t.status != "PASSED"),
            ):
                c1, c2, c3 = st.columns([2,2,1])
                with c1:
                    st.markdown(f"**Tool:** `{t.tool}`")
                with c2:
                    st.markdown(f"**Node:** `{t.node_id}`")
                with c3:
                    st.markdown(
                        f'<span class="{status_class}">{t.status}</span>',
                        unsafe_allow_html=True,
                    )
                if t.log_output and t.log_output != "(no output)":
                    st.markdown("**Log / Traceback:**")
                    st.markdown(
                        f'<div class="log-block">{t.log_output}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.caption("No output captured.")

        # Raw stdout toggle
        with st.expander("📄 Raw pytest stdout"):
            st.code(result.raw_stdout or "(empty)", language="text")


# ────────────────────────────────────────────────────────────────────────────
# Tab 3 — History
# ────────────────────────────────────────────────────────────────────────────
with tabs[2]:
    runs = fetch_runs(tool_filter=tool_filter, status_filter=status_filter)

    st.markdown(f"**{len(runs)} test runs** · filter: `{tool_filter}` / `{status_filter}`")

    if not runs:
        st.info("No runs match the current filters.")
    else:
        df = pd.DataFrame(runs)

        def style_status(val):
            colors = {
                "PASSED":  "background:#052e16;color:#4ade80",
                "FAILED":  "background:#450a0a;color:#f87171",
                "ERROR":   "background:#431407;color:#fb923c",
                "SKIPPED": "background:#1e1b4b;color:#a5b4fc",
            }
            return colors.get(val, "")

        def style_tool(val):
            colors = {
                "Selenium":        "background:#172554;color:#93c5fd",
                "Appium":          "background:#2e1065;color:#c4b5fd",
                "pytest":          "background:#14532d;color:#86efac",
                "Playwright":      "background:#1c1917;color:#fcd34d",
                "API (requests)":  "background:#1e3a5f;color:#67e8f9",
            }
            return colors.get(val, "")

        styled = (
            df[["id","session_id","test_name","tool","status","duration_s","started_at"]]
            .rename(columns={
                "id":"ID","session_id":"Session","test_name":"Test Name",
                "tool":"Tool","status":"Status","duration_s":"Duration (s)",
                "started_at":"Timestamp",
            })
            .style
            .map(style_status, subset=["Status"])
            .map(style_tool,   subset=["Tool"])
            .format({"Duration (s)": "{:.4f}"})
            .set_properties(**{"font-size":"12px","font-family":"IBM Plex Mono, monospace"})
        )
        st.dataframe(styled, width="stretch", height=500)

        # Expandable log viewer
        st.divider()
        st.markdown("##### 🔍 View Test Log")
        if runs:
            # Group by session for display — show file name + status
            sessions = fetch_sessions(limit=200)
            session_map = {s["id"]: s for s in sessions}

            chosen_id = st.selectbox(
                "Select test ID",
                [r["id"] for r in runs],
                format_func=lambda i: next(
                    (
                        f"{session_map.get(r['session_id'], {}).get('file_name', r['test_name'])} "
                        f"— {r['test_name']} [{r['status']}]"
                        for r in runs if r["id"] == i
                    ),
                    str(i)
                ),
            )
            chosen = next((r for r in runs if r["id"] == chosen_id), None)
            if chosen:
                # Show file name header
                sess = session_map.get(chosen["session_id"], {})
                file_label = sess.get("file_name", chosen["test_name"])
                st.caption(f"📄 `{file_label}` · session #{chosen['session_id']} · {chosen['started_at']}")

                st.markdown(
                    f'<div class="log-block">{chosen["log_output"]}</div>',
                    unsafe_allow_html=True,
                )

                st.divider()
                node_path  = chosen["node_id"].split("::")[0]

                # Önce uploads/ içinde ara, sonra direkt proje klasöründe
                uploads_dir = Path(__file__).parent / "uploads"
                possible_paths = [
                    uploads_dir / node_path,                          # uploads/login/tests/...
                    *[p / node_path for p in uploads_dir.iterdir()    # uploads/pom_example/login/tests/...
                    if p.is_dir()],
                    Path(__file__).parent / node_path,                # direkt proje klasöründe
                ]
                file_path = next((p for p in possible_paths if p.exists()), None)
                col_btn, col_info = st.columns([1, 4])
                with col_btn:
                    if st.button("▶ Re-run", type="primary", key="history_rerun_btn"):
                        if file_path and file_path.exists():
                            st.session_state["rerun_target"] = str(file_path)
                            st.rerun()
                        else:
                            st.error(f"Dosya bulunamadı: `{node_path}`")
                with col_info:
                    st.caption(f"Çalıştırılacak dosya: `{node_path}`")


# ────────────────────────────────────────────────────────────────────────────
# Tab 4 — How It Works
# ────────────────────────────────────────────────────────────────────────────
with tabs[3]:
    st.markdown("""
## Sistem nasıl çalışıyor?

### Akış
```
.py dosyası yükle  →  Run'a bas  →  pytest çalışır  →  sonuçlar DB'ye kaydedilir  →  UI'da gösterilir
```

### Dosyalar ve sorumlulukları

| Dosya | Ne yapar |
|---|---|
| `database.py` | SQLite tablo oluştur, INSERT, SELECT, GROUP BY |
| `runner.py` | pytest'i subprocess olarak çalıştırır, JSON raporu parse eder |
| `app.py` | Bu Streamlit UI |

### runner.py — Gerçek pytest nasıl çalışıyor?

```python
subprocess.run([
    "python", "-m", "pytest",
    "test_dosyan.py",
    "--json-report",              # JSON çıktı üret
    "--json-report-file=r.json",  # dosyaya kaydet
    "-v",                         # verbose
    "--tb=short",                 # kısa traceback
])
```

`pytest-json-report` eklentisi her testin:
- adını, durumunu (PASSED/FAILED/ERROR)
- süresini (saniye cinsinden)
- traceback ve stdout loglarını

tek bir JSON dosyasına yazar. `runner.py` bunu okur ve SQLite'a kaydeder.

### Tool nasıl tespit ediliyor?

```python
def _infer_tool(node_id, source_code):
    combined = (node_id + source_code).lower()
    if "selenium"   in combined: return "Selenium"
    if "appium"     in combined: return "Appium"
    if "playwright" in combined: return "Playwright"
    if "requests"   in combined: return "API (requests)"
    return "pytest"
```

### SQL şeması

```sql
-- Her pytest koşturmak = 1 session
CREATE TABLE run_sessions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name  TEXT,
    started_at TEXT,
    duration_s REAL,
    total      INTEGER, passed INTEGER, failed INTEGER, errors INTEGER
);

-- Her test = 1 satır
CREATE TABLE test_runs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER REFERENCES run_sessions(id),
    test_name  TEXT, node_id TEXT, tool TEXT,
    status     TEXT,       -- PASSED / FAILED / ERROR / SKIPPED
    duration_s REAL,
    log_output TEXT,
    started_at TEXT
);
```

### Kendi test dosyanı nasıl yazarsın?

```python
# my_tests.py
def test_homepage_loads():
    # Gerçek Selenium:
    # driver = webdriver.Chrome()
    # driver.get("https://mysite.com")
    # assert "Home" in driver.title
    assert True  # placeholder

def test_api_returns_200():
    import requests
    response = requests.get("https://httpbin.org/get")
    assert response.status_code == 200
```

Dosyayı sisteme yükle → **Run pytest** → sonuçlar otomatik kaydedilir.
""")
