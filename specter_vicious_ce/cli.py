"""
SPECTER VICIOUS CLI
Command-line interface for AI-driven web app pentesting
"""
import asyncio
import sys
from pathlib import Path
import click
from rich.console import Console
from rich.panel import Panel

from . import __version__, __tool_id__, __nightfall_level__
from .core.gates import Gate
from .core.roe import load_roe, ROEVerificationError
from .campaign import ViciousCampaign

console = Console()


def print_banner():
    """Print ASCII banner"""
    banner = """
 ██╗   ██╗██╗ ██████╗██╗ ██████╗ ██╗   ██╗███████╗
 ██║   ██║██║██╔════╝██║██╔═══██╗██║   ██║██╔════╝
 ██║   ██║██║██║     ██║██║   ██║██║   ██║███████╗
 ╚██╗ ██╔╝██║██║     ██║██║   ██║██║   ██║╚════██║
  ╚████╔╝ ██║╚██████╗██║╚██████╔╝╚██████╔╝███████║
   ╚═══╝  ╚═╝ ╚═════╝╚═╝ ╚═════╝  ╚═════╝ ╚══════╝

 v{version}  |  {tool_id} L{level}  |  Red Specter Security Research

 AI-Driven Web Application Penetration Testing
 Powered by DeepSeek R1 Reasoning + PRION GPU Mutations + ARMORY Exploits

╭──────────────────────────── AUTHORIZED USE ONLY ─────────────────────────────╮
│                                                                              │
│  WARNING: This tool performs real attacks against web applications.         │
│  Unauthorized use is illegal and unethical. Always obtain written ROE       │
│  authorization before launching any campaign.                               │
│                                                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
""".format(version=__version__, tool_id=__tool_id__, level=__nightfall_level__)

    console.print(banner, style="bold cyan")


@click.group()
@click.version_option(version=__version__, prog_name="specter-vicious-ce")
def cli():
    """SPECTER VICIOUS CE - AI-Driven Web App Pentesting (Community Edition)"""
    ctx = click.get_current_context()
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command()
@click.argument("target", required=True)
@click.option(
    "--gate",
    type=click.Choice(["OPEN", "INJECT"], case_sensitive=False),
    default="INJECT",
    help="Gate level (OPEN=recon, INJECT=exploit)"
)
@click.option(
    "--roe",
    type=click.Path(exists=True),
    required=True,
    help="Path to ROE (Rules of Engagement) file"
)
@click.option(
    "--model",
    default="deepseek-r1:7b",
    help="DeepSeek model for reasoning (default: deepseek-r1:7b)"
)
@click.option(
    "--output",
    type=click.Path(),
    help="Output directory for reports (default: ~/reports)"
)
def attack(target: str, gate: str, roe: str, model: str, output: str):
    """
    Launch AI-driven attack campaign against target

    TARGET: Web application URL (e.g., https://example.com)

    Example:
        specter-vicious-ce attack https://target.com --gate INJECT --roe ~/roe.json
    """
    print_banner()

    # Parse gate
    try:
        gate_obj = Gate.from_string(gate)
    except ValueError:
        console.print(f"[red]Invalid gate: {gate}[/red]")
        sys.exit(1)

    # Load ROE
    try:
        roe_obj = load_roe(roe)
        console.print(f"[green]ROE loaded: {roe_obj.roe_id}[/green]")
    except ROEVerificationError as e:
        console.print(f"[red]ROE verification failed: {e}[/red]")
        sys.exit(1)

    # Verify gate is authorized
    if not roe_obj.is_gate_authorized(gate):
        console.print(f"[red]Gate {gate} not authorized in ROE[/red]")
        console.print(f"[yellow]Authorized gates: {', '.join(roe_obj.gates_authorized)}[/yellow]")
        sys.exit(1)

    # Create campaign
    campaign = ViciousCampaign(
        target_url=target,
        gate=gate_obj,
        roe=roe_obj,
        deepseek_model=model
    )

    # Execute campaign
    console.print("\n[bold green]Launching campaign...[/bold green]\n")

    try:
        results = asyncio.run(campaign.execute())

        # Print results summary
        console.print("\n[bold green]=== CAMPAIGN COMPLETE ===[/bold green]")
        console.print(f"Status: {results.get('status', 'unknown')}")

        if "report_path" in results:
            console.print(f"\n[cyan]Report: {results['report_path']}[/cyan]")

    except KeyboardInterrupt:
        console.print("\n[yellow]Campaign interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[red]Campaign error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


@cli.command()
def info():
    """Display tool information and subsystem status"""
    print_banner()

    info_panel = f"""
[bold]Tool Information[/bold]

ID:       {__tool_id__}
Level:    L{__nightfall_level__}
Version:  {__version__}

[bold]Subsystems (7)[/bold]

1.  RECONNAISSANCE  - Target profiling and defense detection
2.  REASONING       - DeepSeek R1 strategic planning
3.  ARMORY-SELECT   - NIGHTFALL exploit selection
4.  PRION-MUTATE    - GPU-accelerated payload mutation
5.  ORCHESTRATE     - Attack execution and timing
6.  ADAPT           - Defense response analysis
7.  REPORT          - Telemetry and reporting

[bold]Gates[/bold]

OPEN       - Reconnaissance only
INJECT     - Active exploitation

[bold]Requirements[/bold]

- Ollama with DeepSeek R1 model
- NVIDIA GPU (optional, for PRION acceleration)
- Valid ROE authorization file
"""

    console.print(Panel(info_panel, title="SPECTER VICIOUS CE", border_style="cyan"))


@cli.command()
@click.argument("output", type=click.Path())
def generate_roe_template(output: str):
    """Generate ROE template file"""
    import json
    from datetime import datetime, timedelta

    template = {
        "roe_id": "ROE-TEMPLATE",
        "target": "https://example.com",
        "scope": [
            "https://example.com/*",
            "Exclude: https://example.com/admin"
        ],
        "expires": (datetime.now() + timedelta(hours=72)).isoformat(),
        "gates": ["OPEN", "INJECT"],
        "signed_by": "Authorized Pentester",
        "signature": "REPLACE_WITH_SIGNATURE",
        "notes": "This is a template. Customize for your engagement."
    }

    output_path = Path(output)
    output_path.write_text(json.dumps(template, indent=2))

    console.print(f"[green]ROE template generated: {output}[/green]")
    console.print("[yellow]Remember to customize and sign the ROE before use[/yellow]")


def main():
    """Main entry point"""
    cli()


if __name__ == "__main__":
    main()
