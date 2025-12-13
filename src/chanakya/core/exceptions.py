class ChanakyaError(Exception):
    pass

class LLMGenerationError(ChanakyaError):
    pass

class ToolExecutionError(ChanakyaError):
    pass

class SessionNotFoundError(ChanakyaError):
    pass