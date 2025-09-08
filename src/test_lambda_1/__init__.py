from importlib.metadata import version

__version__ = version(__package__)  # type: ignore # __package__ will never be None here
