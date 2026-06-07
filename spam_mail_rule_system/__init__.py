"""Rule-based spam mail recognition system."""


def launch_app() -> None:
    from .app import launch_app as _launch_app

    _launch_app()


__all__ = ["launch_app"]
