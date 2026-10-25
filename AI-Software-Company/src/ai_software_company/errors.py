"""Domain errors carry safe messages, never untrusted input values."""


class CompanyError(Exception):
    """Base for expected, user-actionable foundation failures."""


class ConfigurationError(CompanyError):
    """Configuration could not be read or does not satisfy the schema."""


class WorkspaceError(CompanyError):
    """A workspace identity or filesystem boundary was rejected."""


class StateValidationError(CompanyError):
    """A project snapshot violates its structural contract."""


class StateStorageError(CompanyError):
    """State could not be safely read or persisted."""


class StateNotFoundError(StateStorageError):
    """The requested project has no saved snapshot."""


class StateConflictError(StateStorageError):
    """The submitted revision is not the currently stored revision."""


class StateCorruptionError(StateStorageError):
    """Storage schema or saved data is invalid; no automatic reset is allowed."""
