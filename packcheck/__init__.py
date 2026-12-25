"""Check an English test and its answer key before anyone else sees them."""
from .engine import Report, check

__version__ = "0.1.0"
__all__ = ["Report", "check", "__version__"]
