import typer

from speclearn.commands.guard import guard

app = typer.Typer(
    name="speclearn",
    help="Teach developers to work with AI agents safely.",
)


app.command("guard")(guard)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


if __name__ == "__main__":
    app()
