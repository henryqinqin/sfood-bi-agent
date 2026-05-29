"""Unit tests for domain prompt resolution."""


def test_cfo_prompt_default():
    from prompts import get_domain_prompt
    prompt = get_domain_prompt("cfo")
    assert "CFO" in prompt
    assert "margin" in prompt.lower() or "cost" in prompt.lower()


def test_coo_prompt():
    from prompts import get_domain_prompt
    prompt = get_domain_prompt("coo")
    assert "COO" in prompt
    assert "turnover" in prompt.lower() or "staff" in prompt.lower()


def test_cpo_prompt():
    from prompts import get_domain_prompt
    prompt = get_domain_prompt("cpo")
    assert "CPO" in prompt
    assert "supplier" in prompt.lower() or "procurement" in prompt.lower()


def test_case_insensitive():
    from prompts import get_domain_prompt
    assert get_domain_prompt("CFO") == get_domain_prompt("cfo")
    assert get_domain_prompt("COO") == get_domain_prompt("coo")


def test_unknown_role_defaults_to_cfo():
    from prompts import get_domain_prompt
    prompt = get_domain_prompt("unknown_role")
    cfo_prompt = get_domain_prompt("cfo")
    assert prompt == cfo_prompt


def test_none_role_defaults_to_cfo():
    from prompts import get_domain_prompt
    prompt = get_domain_prompt(None)
    cfo_prompt = get_domain_prompt("cfo")
    assert prompt == cfo_prompt
