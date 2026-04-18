import typer

from speclearn.commands.guard import guard
from speclearn.commands.init import init
from speclearn.commands.plan import plan

app = typer.Typer(
    name="speclearn",
    help="Teach developers to work with AI agents safely.",
)


app.command("guard")(guard)
app.command("plan")(plan)
app.command("init")(init)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


if __name__ == "__main__":
    app()
