import os
import shutil
import subprocess
import sys
import logging
from fastmcp import FastMCP

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hermes_mcp")

# Create the FastMCP server with name 'Hermes MCP'
mcp = FastMCP("Hermes MCP")

@mcp.tool()
def hermes_chat(query: str) -> str:
    """Run a query through the Hermes chat command-line interface.
    
    Use this tool to offload complex tasks, architectural planning, or deep research to the Hermes agent.
    
    Args:
        query: The question or instruction to send to Hermes.
    """
    executable = shutil.which(os.environ.get("HERMES_CLI") or "hermes")
    if not executable:
        return "Error: Hermes CLI not found. Configure HERMES_CLI or PATH."
    try:
        timeout = int(os.environ.get("HERMES_TIMEOUT_SECONDS", "120"))
        if not 1 <= timeout <= 3600:
            raise ValueError
    except ValueError:
        return "Error: HERMES_TIMEOUT_SECONDS must be an integer from 1 to 3600."

    try:
        result = subprocess.run(
            [executable, "chat", "-q", query],
            capture_output=True, text=True, check=True, timeout=timeout,
            stdin=subprocess.DEVNULL,
        )
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        logger.warning("Hermes timed out after %d seconds", timeout)
        return "Error: Hermes timed out."
    except subprocess.CalledProcessError as exc:
        logger.error("Hermes exited with status %d", exc.returncode)
    except (OSError, ValueError) as exc:
        logger.error("Hermes CLI failure (%s)", type(exc).__name__)
    return "Error: Hermes CLI execution failed."


if __name__ == "__main__":
    # Check if we should run as SSE from command line args
    if "--transport" in sys.argv:
        idx = sys.argv.index("--transport")
        if idx + 1 < len(sys.argv) and sys.argv[idx+1] == "sse":
            logger.info("Starting Hermes MCP Server on SSE...")
            mcp.run(transport="sse")
        else:
            mcp.run()
    else:
        logger.info("Starting Hermes MCP Server (default transport)...")
        mcp.run()
