"""CLI: gate a snapshot, analyze it, or diff two snapshots."""
from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from . import analytics
from .harvest import load_json
from .quality import run_gate
from .snapshots import diff_snapshots

app = typer.Typer(help="Real estate market analyzer.", no_args_is_help=True)
console = Console()


def _gated(path: str):
    result = run_gate(load_json(path))
    return result


@app.command()
def analyze(snapshot: str):
    """Quality-gate a snapshot and print neighborhood analytics."""
    gate = _gated(snapshot)
    console.print(f"[green]{len(gate.accepted)} accepted[/], "
                  f"[yellow]{len(gate.quarantined)} quarantined[/]")
    for raw, reason in gate.quarantined:
        console.print(f"  [yellow]quarantined[/] {raw.listing_id}: {reason}")

    table = Table("neighborhood", "count", "median R$/m²", "min", "max")
    for hood, s in analytics.neighborhood_stats(gate.accepted).items():
        table.add_row(hood, str(s["count"]),
                      f"{s['median_price_per_m2']:,.0f}",
                      f"{s['min_price_per_m2']:,.0f}",
                      f"{s['max_price_per_m2']:,.0f}")
    console.print(table)

    deals = analytics.find_deals(gate.accepted)
    if deals:
        console.print("\n[bold cyan]Deals (below neighborhood mean):[/]")
        for d in deals:
            console.print(f"  {d.listing_id} {d.neighborhood}: "
                          f"R$/m² {d.price_per_m2}")


@app.command()
def diff(week1: str, week2: str):
    """Diff two snapshots: new listings, price cuts, re-listings."""
    prev = run_gate(load_json(week1)).accepted
    cur = run_gate(load_json(week2)).accepted
    d = diff_snapshots(prev, cur)
    console.print(f"[green]{len(d.new_listings)} new[/], "
                  f"[cyan]{len(d.price_cuts)} price cuts[/], "
                  f"[magenta]{len(d.relisted)} re-listed[/]")
    for c in d.price_cuts:
        console.print(f"  cut: {c.neighborhood} {c.old_price} -> {c.new_price} "
                      f"({c.pct:+.1f}%)")
    for r in d.relisted:
        console.print(f"  relisted: {r.listing_id} ({r.neighborhood})")


if __name__ == "__main__":
    app()
