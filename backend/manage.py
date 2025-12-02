from __future__ import annotations

import typer
from pathlib import Path

from app import crud, importer, scraper
from app.database import get_session

app = typer.Typer(help="Management commands for CT Municipal Jobs")


@app.command()
def import_csv(path: str):
    csv_path = Path(path)
    if not csv_path.exists():
        raise typer.BadParameter(f"CSV file not found: {path}")
    with get_session() as db:
        count = importer.import_municipalities(db, csv_path)
    typer.echo(f"Imported {count} municipalities from {path}")


@app.command()
def scrape_jobs():
    with get_session() as db:
        total = scraper.scrape_all(db)
    typer.echo(f"Scraped {total} job postings")


@app.command()
def seed_sample():
    with get_session() as db:
        crud.create_sample_data(db)
    typer.echo("Seeded sample municipalities and jobs")


if __name__ == "__main__":
    app()
