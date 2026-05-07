import io
import json
import shutil
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from database import init_db, insert_session, insert_test_run

# ── Directories ───────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
UPLOADS_DIR = BASE_DIR / "uploads" #yuklenen dosyalar uploadsa
REPORTS_DIR = BASE_DIR / "reports" #pytest json raporları reportsa kaydedilir
UPLOADS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)


# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class TestResult:
    test_name:  str
    node_id:    str
    tool:       str
    status:     str        # PASSED / FAILED / ERROR / SKIPPED
    duration_s: float
    log_output: str


@dataclass
class RunResult:
    session_id:  int
    file_name:   str
    started_at:  str
    duration_s:  float
    tests:       list[TestResult] = field(default_factory=list)
    raw_stdout:  str = ""
    error_msg:   str = ""

    @property
    def total(self):     return len(self.tests)
    @property
    def passed(self):    return sum(1 for t in self.tests if t.status == "PASSED")
    @property
    def failed(self):    return sum(1 for t in self.tests if t.status == "FAILED")
    @property
    def errors(self):    return sum(1 for t in self.tests if t.status == "ERROR")
    @property
    def pass_rate(self):
        return round(self.passed / self.total * 100, 1) if self.total else 0.0


# ── File helpers ──────────────────────────────────────────────────────────────

def save_uploaded_file(file_bytes: bytes, original_name: str) -> Path:
    """Write a single .py file to uploads/ and return its Path."""
    dest = UPLOADS_DIR / original_name
    dest.write_bytes(file_bytes)
    return dest


def save_uploaded_zip(file_bytes: bytes, original_name: str) -> tuple[Path, list[str]]:
    """
    Extract a ZIP to uploads/<stem>/ preserving the full folder tree.

    Returns:
        extract_dir  — Path to the extracted root
        py_files     — list of relative .py paths found (for display)

    Security: strips absolute paths and '..' so nothing escapes uploads/.
    """
    stem        = Path(original_name).stem
    extract_dir = UPLOADS_DIR / stem

    # Remove previous extraction with same name
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True)

    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
        for member in zf.infolist():
            parts      = Path(member.filename).parts
            safe_parts = [p for p in parts
                          if p not in ("", "..", ".")
                          and not Path(p).is_absolute()]
            if not safe_parts:
                continue
            dest = extract_dir.joinpath(*safe_parts)
            if member.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(member.filename))

    py_files = sorted(
        str(p.relative_to(extract_dir))
        for p in extract_dir.rglob("*.py")
        if not any(part.startswith(".") for part in p.parts)
    )
    return extract_dir, py_files


# ── Tool inference ────────────────────────────────────────────────────────────

def _infer_tool(node_id: str, source_code: str) -> str:
    combined = (node_id + source_code).lower()
    if "selenium"   in combined: return "Selenium"
    if "appium"     in combined: return "Appium"
    if "playwright" in combined: return "Playwright"
    if "requests"   in combined: return "API (requests)"
    return "pytest"


# ── Shared pytest runner (used by both single-file and folder) ────────────────

def _run_pytest(
    target: Path,          # file OR directory
    label:  str,           # displayed as file_name in DB
    source_code: str = "", # for tool inference
    extra_args: list[str] | None = None,
) -> RunResult:
    """Internal: run pytest on target, parse JSON report, persist, return RunResult."""
    init_db()

    report_path = REPORTS_DIR / f"{target.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    started_at  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cmd = [
        sys.executable, "-m", "pytest",
        str(target),
        "--json-report",
        f"--json-report-file={report_path}",
        "-v",
        "--tb=short",
        "--no-header",
        "-p", "no:warnings",
    ] + (extra_args or [])

    t0 = datetime.now()
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=180,
        cwd=str(target if target.is_dir() else target.parent),
    )
    duration_s = (datetime.now() - t0).total_seconds()
    raw_stdout = proc.stdout + proc.stderr

    tests: list[TestResult] = []
    error_msg = ""

    if report_path.exists():
        try:
            report = json.loads(report_path.read_text())
            for item in report.get("tests", []):
                node_id   = item.get("nodeid", "")
                test_name = node_id.split("::")[-1] if "::" in node_id else node_id
                outcome   = item.get("outcome", "unknown").upper()
                status    = {"PASSED":"PASSED","FAILED":"FAILED",
                             "ERROR":"ERROR","SKIPPED":"SKIPPED"}.get(outcome, outcome)
                dur       = round(item.get("call", {}).get("duration", 0), 4)

                log_parts  = []
                call_phase = item.get("call", {})
                if call_phase.get("stdout"):
                    log_parts.append("── stdout ──\n" + call_phase["stdout"])
                if call_phase.get("longrepr"):
                    log_parts.append("── traceback ──\n" + str(call_phase["longrepr"]))
                for phase in ("setup", "teardown"):
                    p = item.get(phase, {})
                    if p.get("longrepr"):
                        log_parts.append(f"── {phase} error ──\n" + str(p["longrepr"]))
                log_output = "\n".join(log_parts) or "(no output)"

                # Read source file for this specific test if not already provided
                sc = source_code
                if not sc and "::" in node_id:
                    try:
                        sc = (target / node_id.split("::")[0]).read_text(errors="replace") \
                             if target.is_dir() else source_code
                    except Exception:
                        pass

                tests.append(TestResult(
                    test_name  = test_name,
                    node_id    = node_id,
                    tool       = _infer_tool(node_id, sc),
                    status     = status,
                    duration_s = dur,
                    log_output = log_output,
                ))
        except Exception as e:
            error_msg = f"Failed to parse JSON report: {e}"
    else:
        error_msg = "pytest did not produce a report. Possible syntax/import error."
        if any(k in raw_stdout for k in ("SyntaxError","ImportError","ModuleNotFoundError")):
            error_msg += "\n\n" + raw_stdout[:3000]

    passed = sum(1 for t in tests if t.status == "PASSED")
    failed = sum(1 for t in tests if t.status == "FAILED")
    errors = sum(1 for t in tests if t.status == "ERROR")

    session_id = insert_session(
        file_name  = label,
        started_at = started_at,
        duration_s = round(duration_s, 3),
        total      = len(tests),
        passed     = passed,
        failed     = failed,
        errors     = errors,
    )
    for t in tests:
        insert_test_run(
            session_id = session_id,
            test_name  = t.test_name,
            node_id    = t.node_id,
            tool       = t.tool,
            status     = t.status,
            duration_s = t.duration_s,
            log_output = t.log_output,
            started_at = started_at,
        )

    return RunResult(
        session_id = session_id,
        file_name  = label,
        started_at = started_at,
        duration_s = round(duration_s, 3),
        tests      = tests,
        raw_stdout = raw_stdout,
        error_msg  = error_msg,
    )


# ── Streaming runner (yields lines live, then returns RunResult) ──────────────

def stream_pytest(
    target: Path,
    label:  str,
    source_code: str = "",
    extra_args: list[str] | None = None,
):
    """
    Generator that yields log lines in real time, then yields the final RunResult.

    Usage in Streamlit:
        for item in stream_pytest(path, label):
            if isinstance(item, str):
                # a log line — update your st.empty() here
            else:
                # item is RunResult — run is complete
                result = item

    Yields: str (log lines)  then  RunResult (last item)
    """
    init_db()

    report_path = REPORTS_DIR / f"{target.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    started_at  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cmd = [
        sys.executable, "-m", "pytest",
        str(target),
        "--json-report",
        f"--json-report-file={report_path}",
        "-v",
        "--tb=short",
        "--no-header",
        "-p", "no:warnings",
        "-s",   # don't capture stdout so we see print() calls live
    ] + (extra_args or [])

    t0        = datetime.now()
    log_lines = []

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,   # merge stderr into stdout
        text=True,
        bufsize=1,                  # line-buffered
        cwd=str(target if target.is_dir() else target.parent),
    )

    # Stream lines as they arrive
    for line in proc.stdout:
        line = line.rstrip("\n")
        log_lines.append(line)
        yield line                  # ← Streamlit reads this in real time

    proc.wait()
    duration_s = (datetime.now() - t0).total_seconds()
    raw_stdout = "\n".join(log_lines)

    # Parse JSON report (same logic as _run_pytest)
    tests: list[TestResult] = []
    error_msg = ""

    if report_path.exists():
        try:
            report = json.loads(report_path.read_text())
            for item in report.get("tests", []):
                node_id   = item.get("nodeid", "")
                test_name = node_id.split("::")[-1] if "::" in node_id else node_id
                outcome   = item.get("outcome", "unknown").upper()
                status    = {"PASSED":"PASSED","FAILED":"FAILED",
                             "ERROR":"ERROR","SKIPPED":"SKIPPED"}.get(outcome, outcome)
                dur       = round(item.get("call", {}).get("duration", 0), 4)

                log_parts  = []
                call_phase = item.get("call", {})
                if call_phase.get("stdout"):
                    log_parts.append("── stdout ──\n" + call_phase["stdout"])
                if call_phase.get("longrepr"):
                    log_parts.append("── traceback ──\n" + str(call_phase["longrepr"]))
                for phase in ("setup", "teardown"):
                    p = item.get(phase, {})
                    if p.get("longrepr"):
                        log_parts.append(f"── {phase} error ──\n" + str(p["longrepr"]))
                log_output = "\n".join(log_parts) or "(no output)"

                sc = source_code
                if not sc and "::" in node_id:
                    try:
                        sc = (target / node_id.split("::")[0]).read_text(errors="replace") \
                             if target.is_dir() else source_code
                    except Exception:
                        pass

                tests.append(TestResult(
                    test_name=test_name, node_id=node_id,
                    tool=_infer_tool(node_id, sc),
                    status=status, duration_s=dur, log_output=log_output,
                ))
        except Exception as e:
            error_msg = f"Failed to parse JSON report: {e}"
    else:
        error_msg = "pytest did not produce a report."
        if any(k in raw_stdout for k in ("SyntaxError","ImportError","ModuleNotFoundError")):
            error_msg += "\n\n" + raw_stdout[:3000]

    passed = sum(1 for t in tests if t.status == "PASSED")
    failed = sum(1 for t in tests if t.status == "FAILED")
    errors = sum(1 for t in tests if t.status == "ERROR")

    session_id = insert_session(
        file_name=label, started_at=started_at,
        duration_s=round(duration_s, 3),
        total=len(tests), passed=passed, failed=failed, errors=errors,
    )
    for t in tests:
        insert_test_run(
            session_id=session_id, test_name=t.test_name, node_id=t.node_id,
            tool=t.tool, status=t.status, duration_s=t.duration_s,
            log_output=t.log_output, started_at=started_at,
        )

    yield RunResult(
        session_id=session_id, file_name=label,
        started_at=started_at, duration_s=round(duration_s, 3),
        tests=tests, raw_stdout=raw_stdout, error_msg=error_msg,
    )


# ── Script detection ─────────────────────────────────────────────────────────

def is_plain_script(file_path: Path) -> bool:
    """
    Returns True if the file has NO def test_ functions → plain script.
    Returns False if it has pytest-style tests.
    """
    try:
        source = file_path.read_text(errors="replace")
        return "def test_" not in source
    except Exception:
        return False


def has_any_test_files(folder_path: Path) -> bool:
    """Returns True if any .py file in the folder contains def test_."""
    for py in folder_path.rglob("*.py"):
        try:
            if "def test_" in py.read_text(errors="replace"):
                return True
        except Exception:
            pass
    return False


# ── Plain script streamer ─────────────────────────────────────────────────────

def stream_script(file_path: Path) -> "Generator":
    """
    Run a plain Python script with `python file.py`, stream its output live,
    then yield a RunResult with a single synthetic test entry.

    The test is PASSED if exit code == 0, FAILED otherwise.
    """
    init_db()
    started_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    label      = file_path.name
    tool       = _infer_tool(file_path.name, "")
    try:
        tool = _infer_tool("", file_path.read_text(errors="replace"))
    except Exception:
        pass

    cmd = [sys.executable, str(file_path)]

    t0        = datetime.now()
    log_lines = []

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        cwd=str(file_path.parent),
    )

    for line in proc.stdout:
        line = line.rstrip("\n")
        log_lines.append(line)
        yield line

    proc.wait()
    duration_s = (datetime.now() - t0).total_seconds()
    raw_stdout = "\n".join(log_lines)

    status     = "PASSED" if proc.returncode == 0 else "FAILED"
    log_output = raw_stdout or "(no output)"

    # Save as a single synthetic test row
    session_id = insert_session(
        file_name  = label,
        started_at = started_at,
        duration_s = round(duration_s, 3),
        total      = 1,
        passed     = 1 if status == "PASSED" else 0,
        failed     = 1 if status == "FAILED" else 0,
        errors     = 0,
    )
    insert_test_run(
        session_id = session_id,
        test_name  = label,
        node_id    = label,
        tool       = tool,
        status     = status,
        duration_s = round(duration_s, 3),
        log_output = log_output,
        started_at = started_at,
    )

    yield RunResult(
        session_id = session_id,
        file_name  = label,
        started_at = started_at,
        duration_s = round(duration_s, 3),
        tests      = [TestResult(
            test_name  = label,
            node_id    = label,
            tool       = tool,
            status     = status,
            duration_s = round(duration_s, 3),
            log_output = log_output,
        )],
        raw_stdout = raw_stdout,
        error_msg  = "" if status == "PASSED" else f"Script exited with code {proc.returncode}",
    )


# ── Public API ────────────────────────────────────────────────────────────────

def run_pytest_file(file_path: Path, extra_args: list[str] | None = None) -> RunResult:
    """Run pytest on a single .py file."""
    try:
        source_code = file_path.read_text(errors="replace")
    except Exception:
        source_code = ""
    return _run_pytest(file_path, file_path.name, source_code, extra_args)


def run_pytest_folder(folder_path: Path, extra_args: list[str] | None = None) -> RunResult:
    """Run pytest on an extracted ZIP folder."""
    return _run_pytest(folder_path, folder_path.name + "/", extra_args=extra_args)


def smart_stream(target: Path) -> "Generator":
    """
    Auto-detect and stream:
      - Plain script (.py with no def test_)  → stream_script()
      - pytest file (.py with def test_)      → stream_pytest()
      - Folder (from ZIP)                     → stream_pytest() on folder
                                                OR stream_script() on first .py
                                                if no test_ files found
    """
    if target.is_file():
        if is_plain_script(target):
            yield from stream_script(target)
        else:
            yield from stream_pytest(target, target.name)
    else:
        # Folder (ZIP extract)
        if has_any_test_files(target):
            yield from stream_pytest(target, target.name + "/")
        else:
            # Find first .py file and run it as a script
            py_files = sorted(target.rglob("*.py"))
            py_files = [p for p in py_files
                        if not any(part.startswith(".") or part == "__pycache__"
                                   for part in p.parts)]
            if py_files:
                yield from stream_script(py_files[0])
            else:
                # Nothing runnable
                yield "No runnable Python files found in ZIP."
                yield RunResult(
                    session_id=0, file_name=target.name,
                    started_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    duration_s=0, error_msg="No .py files found.",
                )
