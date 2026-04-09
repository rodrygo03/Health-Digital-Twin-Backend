TOOL_DEFINITIONS = [
    {
        "name": "query_deterministic_model",
        "description": (
            "Compute the user's current physiological state vector. "
            "Returns a UserStateVector — a set of weights representing "
            "the user's health state. Call this when you need a fresh "
            "state calculation or when the user asks about their current "
            "state and you don't already have it for this turn."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "focus_dimensions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": (
                        "Optional list of named dimensions to emphasise "
                        "(e.g. ['recovery', 'stress']). Leave empty for full state."
                    ),
                },
                "include_delta": {
                    "type": "boolean",
                    "description": "If true, include change vs previous snapshot.",
                    "default": True,
                },
            },
            "required": [],
        },
    }
]