"""Domain prompts for S.Food Group BI Agent."""

from prompts.cfo_prompt import CFO_PROMPT
from prompts.coo_prompt import COO_PROMPT
from prompts.cpo_prompt import CPO_PROMPT


def get_domain_prompt(role: str) -> str:
    """Return the system prompt for the given executive role.

    Args:
        role: 'cfo', 'coo', or 'cpo' (case-insensitive). Defaults to CFO.

    Returns:
        Domain-specific system prompt string.
    """
    role_lower = role.lower().strip() if role else "cfo"
    if role_lower == "coo":
        return COO_PROMPT
    if role_lower == "cpo":
        return CPO_PROMPT
    return CFO_PROMPT


__all__ = ["get_domain_prompt", "CFO_PROMPT", "COO_PROMPT", "CPO_PROMPT"]
