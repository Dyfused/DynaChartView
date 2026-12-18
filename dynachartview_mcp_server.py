"""
DynaChartView MCP Server
========================
MCP (Model Context Protocol) server that wraps the DynaChartView C++ CLI tool,
exposing chart rendering and chart info extraction as callable tools for AI agents.

Usage:
    python dynachart_mcp_server.py                     # stdio mode (for Hermes/Claude)
    python dynachartview_mcp_server.py --transport http # Streamable HTTP mode
    python dynachartview_mcp_server.py --transport sse  # Legacy HTTP SSE mode

Requirements:
    pip install fastmcp

Configure in Hermes ~/.hermes/config.yaml
(or C:/Users/<username>/AppData/Local/hermes/config.yaml):
    mcp_servers:
      dynachart:
        command: "python"
        args: ["path/to/dynachart_mcp_server.py"]
        env:
          DYNA_CHART_VIEW_PATH: "path/to/DynaChartView.exe"  # optional, auto-detected
"""

import os
import re
import sys
import subprocess
import json
import tempfile
import shutil
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Load .env
# ---------------------------------------------------------------------------

def _load_dotenv() -> None:
    """Load KEY=VALUE pairs from a .env file without overriding existing env vars.

    Looks for .env next to this script and in the current working directory.
    """
    script_dir = Path(__file__).resolve().parent
    seen = set()
    for env_file in (script_dir / ".env", Path.cwd() / ".env"):
        try:
            resolved = env_file.resolve()
        except OSError:
            continue
        if resolved in seen or not resolved.is_file():
            continue
        seen.add(resolved)
        try:
            lines = resolved.read_text(encoding="utf-8-sig").splitlines()
        except OSError:
            continue
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
                continue
            value = value.strip()
            if not (len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"')):
                value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            if key == "DYNA_CHART_VIEW_PATH" and value:
                exe = Path(os.path.expanduser(value))
                if not exe.is_absolute():
                    value = str((resolved.parent / exe).resolve())
            os.environ.setdefault(key, value)


_load_dotenv()

# ---------------------------------------------------------------------------
# Find the DynaChartView executable
# ---------------------------------------------------------------------------

def _find_executable() -> str:
    """Locate the DynaChartView executable.

    Resolution order:
      1. DYNA_CHART_VIEW_PATH environment variable
      2. ./DynaChartView (cwd)
      3. ./build/Release/DynaChartView.exe  (Windows build dir)
      4. ./build/DynaChartView  (Linux/macOS build dir)
      5. DynaChartView on PATH
    """
    # 1. Env var
    env_path = os.environ.get("DYNA_CHART_VIEW_PATH")
    if env_path:
        exe = Path(env_path)
        if exe.is_file():
            return str(exe.absolute())
        # maybe it's a directory
        for name in ("DynaChartView.exe", "DynaChartView"):
            candidate = exe / name
            if candidate.is_file():
                return str(candidate.absolute())

    # 2. Relative to this script's directory
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir / "DynaChartView.exe",
        script_dir / "DynaChartView",
        script_dir / "build" / "Release" / "DynaChartView.exe",
        script_dir / "build" / "DynaChartView",
        script_dir / "out" / "build" / "x64-Release" / "bin" / "DynaChartView.exe", # for MSVC build
        Path.cwd() / "DynaChartView.exe",
        Path.cwd() / "DynaChartView",
        Path.cwd() / "build" / "Release" / "DynaChartView.exe",
        Path.cwd() / "build" / "DynaChartView",
        Path.cwd() / "out" / "build" / "x64-Release" / "bin" / "DynaChartView.exe", # for MSVC build
    ]
    for c in candidates:
        if c.is_file():
            return str(c.absolute())

    # 3. PATH search
    path_exe = shutil.which("DynaChartView")
    if path_exe:
        return path_exe

    raise FileNotFoundError(
        "DynaChartView executable not found. "
        "Set DYNA_CHART_VIEW_PATH env var or place the exe next to this script."
    )


# ---------------------------------------------------------------------------
# Helper: run the CLI and capture output
# ---------------------------------------------------------------------------

def _run_cli(*args: str, timeout: int = 120) -> dict:
    """Run DynaChartView with given args, return parsed result."""
    exe = _find_executable()
    cmd = [exe] + list(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Process timed out after {timeout}s"}
    except FileNotFoundError as e:
        return {"success": False, "error": str(e)}
    except OSError as e:
        return {"success": False, "error": f"OS error: {e}"}

    return {
        "success": result.returncode == 0,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def _parse_chart_info_from_stdout(stdout: str) -> dict:
    """Extract structured chart info from the CLI's stdout."""
    info = {}
    for line in stdout.splitlines():
        line = line.strip()
        if line.startswith("Notes (Center):"):
            info["center_notes"] = int(line.split(":")[1].strip())
        elif line.startswith("Notes (Left):"):
            info["left_notes"] = int(line.split(":")[1].strip())
        elif line.startswith("Notes (Right):"):
            info["right_notes"] = int(line.split(":")[1].strip())
        elif line.startswith("Tap Count:"):
            info["tap_count"] = int(line.split(":")[1].strip())
        elif line.startswith("Chain Count:"):
            info["chain_count"] = int(line.split(":")[1].strip())
        elif line.startswith("Hold Count:"):
            info["hold_count"] = int(line.split(":")[1].strip())
        elif line.startswith("BPM Changes:"):
            info["bpm_changes"] = int(line.split(":")[1].strip())
        elif line.startswith("Success!"):
            import re
            m = re.search(r"generated in ([\d.]+) seconds", line)
            if m:
                info["render_time_seconds"] = float(m.group(1))
    return info


# ===========================================================================
# MCP Server
# ===========================================================================

try:
    from fastmcp import FastMCP
except ImportError:
    print(
        "FastMCP is required. Install with: pip install fastmcp",
        file=sys.stderr,
    )
    sys.exit(1)

mcp = FastMCP("DynaChartView")


@mcp.tool()
def render_chart(
    xml_path: str,
    output_path: str,
    scale: Optional[float] = None,
    speed: Optional[float] = None,
    bar_span: Optional[int] = None,
    page_limit: Optional[int] = None,
    font_path: Optional[str] = None,
    legacy_render: bool = False,
    use_system_font: bool = False,
) -> str:
    """Render a Dynamite XML chart to a PNG image.

    Args:
        xml_path: Path to the input XML chart file.
        output_path: Path where the output PNG image will be saved.
        scale: Image scale factor (e.g. 0.25, 0.5, 1.0, 1.5). Default is 0.25.
        speed: Display speed — determines bar height (e.g. 0.5, 0.7). Default is 0.5.
        bar_span: Highlight bar line interval (e.g. 2 = every 2 bars). Default is 2.
        page_limit: Number of bars per page (e.g. 32). Default is 32.
        font_path: Custom font file path. If omitted, uses the default system font.
        legacy_render: Use legacy rendering (HOLD notes overlap rather than blend).
        use_system_font: Use system font explicitly.

    Returns:
        JSON string with the result: success status, output path, and chart info.
    """
    args = []
    args.append(xml_path)
    args.append(output_path)

    if scale is not None:
        args.extend(["-s", str(scale)])
    if speed is not None:
        args.extend(["-S", str(speed)])
    if bar_span is not None:
        args.extend(["-b", str(bar_span)])
    if page_limit is not None:
        args.extend(["-l", str(page_limit)])
    if font_path is not None:
        args.extend(["-f", font_path])
    if legacy_render:
        args.append("--legacy-render")
    if use_system_font:
        args.append("--use-system-font")

    result = _run_cli(*args)

    # Parse chart info from stdout
    info = _parse_chart_info_from_stdout(result.get("stdout", ""))

    response = {
        "success": result["success"],
        "output_path": output_path if result["success"] else None,
        "chart_info": info if info else None,
    }

    if not result["success"]:
        response["error"] = result.get("stderr", "Unknown error")
        # Also capture any useful info even on partial success
        if result.get("stdout"):
            response["partial_output"] = result["stdout"]

    return json.dumps(response, indent=2)


@mcp.tool()
def get_chart_info(xml_path: str) -> str:
    """Parse a Dynamite XML chart file and return its metadata.

    Analyzes the chart file and returns note counts per lane, tap/chain/hold
    breakdown, BPM change count, and any parsing warnings.

    Args:
        xml_path: Path to the input XML chart file.

    Returns:
        JSON string with chart metadata or an error description.
    """
    if not os.path.isfile(xml_path):
        return json.dumps({"success": False, "error": f"File not found: {xml_path}"})

    # Use a temporary output to avoid overwriting anything
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        result = _run_cli(xml_path, tmp_path)
    finally:
        if os.path.isfile(tmp_path):
            os.unlink(tmp_path)

    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")

    info = _parse_chart_info_from_stdout(stdout)

    # Extract warnings from stderr
    warnings = []
    for line in stderr.splitlines():
        line = line.strip()
        if line.startswith("Warning:") or "missing" in line.lower():
            warnings.append(line)

    response = {
        "success": True,
        "chart_info": info if info else None,
        "warnings": warnings if warnings else None,
        "parse_flags": result["returncode"],  # non-zero means warnings, not fatal
    }

    if not result["success"] and result["returncode"] > 1:
        response["success"] = False
        response["error"] = stderr or "Failed to parse chart"

    return json.dumps(response, indent=2, ensure_ascii=False)


@mcp.tool()
def list_render_options() -> str:
    """List all available rendering options with their defaults and descriptions.

    Returns a detailed description of every parameter the render_chart tool accepts.
    """
    options = {
        "scale": {
            "type": "float",
            "default": 0.25,
            "min": 0.05,
            "description": "Image scale factor. Higher values produce larger, more detailed images."
        },
        "speed": {
            "type": "float",
            "default": 0.5,
            "min": 0.05,
            "description": "Display speed — determines the height of each bar. Higher values = taller bars."
        },
        "bar_span": {
            "type": "int",
            "default": 2,
            "min": 1,
            "description": "Highlight bar line interval. A value of 2 means every 2nd bar line is emphasized."
        },
        "page_limit": {
            "type": "int",
            "default": 32,
            "min": 1,
            "description": "Number of bars rendered per page/image."
        },
        "font_path": {
            "type": "string",
            "default": "System default",
            "description": "Path to a TrueType font file for text rendering (timestamps, labels)."
        },
        "legacy_render": {
            "type": "bool",
            "default": False,
            "description": "Use legacy rendering mode. When True, overlapping HOLD notes obscure each other instead of blending."
        },
        "use_system_font": {
            "type": "bool",
            "default": False,
            "description": "Explicitly use the system font (Arial on Windows, DejaVu Sans on Linux)."
        }
    }
    return json.dumps(options, indent=2)


@mcp.tool()
def get_executable_info() -> str:
    """Return version and path info about the DynaChartView executable."""
    try:
        exe = _find_executable()
    except FileNotFoundError as e:
        return json.dumps({"found": False, "error": str(e)})

    result = _run_cli("--help", timeout=10)
    return json.dumps({
        "found": True,
        "path": exe,
        "version_output": result.get("stdout", "") + result.get("stderr", ""),
    }, indent=2)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="DynaChartView MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "http"],
        default="stdio",
        help="Transport mode: stdio (default), sse, or streamable HTTP",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind in HTTP mode (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind in HTTP mode (default: 8000)",
    )
    args = parser.parse_args()

    if args.transport == "sse":
        mcp.run(transport="sse", host=args.host, port=args.port)
    elif args.transport == "http":
        mcp.run(transport="streamable-http", host=args.host, port=args.port)
    else:
        mcp.run()
