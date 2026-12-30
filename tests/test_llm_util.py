"""Tests for the pure text-processing helpers in ``hackingBuddyGPT.utils.llm_util``.

``cmd_output_fixer`` and ``remove_wrapping_characters`` sanitise the shell commands
an LLM returns *before* they are executed, so their correctness is security-relevant:
a command left mis-wrapped either fails to run or runs something other than intended.
These helpers previously had no test coverage.
"""

from hackingBuddyGPT.utils.llm_util import (
    assistant_message,
    cmd_output_fixer,
    function_message,
    remove_wrapping_characters,
    render_to_text,
    system_message,
    tool_message,
    user_message,
)


# --- role message helpers ----------------------------------------------------

def test_role_message_helpers():
    assert system_message("hi") == {"role": "system", "content": "hi"}
    assert user_message("hi") == {"role": "user", "content": "hi"}
    assert assistant_message("hi") == {"role": "assistant", "content": "hi"}


def test_tool_and_function_messages():
    assert tool_message("ok", "call_1") == {
        "role": "tool",
        "content": "ok",
        "tool_call_id": "call_1",
    }
    assert function_message("ok", "run_cmd") == {
        "role": "function",
        "content": "ok",
        "name": "run_cmd",
    }


def test_render_to_text_flattens_history():
    history = [system_message("be helpful"), user_message("hello")]
    assert render_to_text(history) == "system: be helpful\nuser: hello"


def test_render_to_text_handles_missing_content():
    # content may be None/absent; it must render as an empty string, not crash
    assert render_to_text([{"role": "assistant"}]) == "assistant:"


# --- remove_wrapping_characters ---------------------------------------------

def test_remove_wrapping_characters_no_wrapper():
    assert remove_wrapping_characters("ls -la", "`'\"") == "ls -la"


def test_remove_wrapping_characters_single_pair():
    assert remove_wrapping_characters('"whoami"', "`'\"") == "whoami"
    assert remove_wrapping_characters("'id'", "`'\"") == "id"
    assert remove_wrapping_characters("`pwd`", "`'\"") == "pwd"


def test_remove_wrapping_characters_nested_pairs():
    assert remove_wrapping_characters('"`ls`"', "`'\"") == "ls"


def test_remove_wrapping_characters_mismatched_ends_untouched():
    assert remove_wrapping_characters('"echo hi', "`'\"") == '"echo hi'


def test_remove_wrapping_characters_too_short():
    assert remove_wrapping_characters("x", "`'\"") == "x"
    assert remove_wrapping_characters("", "`'\"") == ""


# --- cmd_output_fixer --------------------------------------------------------

def test_cmd_output_fixer_plain_command():
    assert cmd_output_fixer("ls -la") == "ls -la"


def test_cmd_output_fixer_strips_dollar_prompt():
    assert cmd_output_fixer("$ whoami") == "whoami"


def test_cmd_output_fixer_strips_quotes_and_backticks():
    assert cmd_output_fixer('"id"') == "id"
    assert cmd_output_fixer("`uname -a`") == "uname -a"


def test_cmd_output_fixer_single_line_backtick_fence():
    assert cmd_output_fixer("```bash\nls -la\n```") == "ls -la"


def test_cmd_output_fixer_single_line_tilde_fence():
    assert cmd_output_fixer("~~~\nwhoami\n~~~") == "whoami"


def test_cmd_output_fixer_multiline_fence():
    # A multi-line fenced block must be unwrapped to its full body. The previous
    # single-line regex could not match this and returned the command with the
    # ``` fences still attached, which then failed to execute.
    cmd = "```bash\ncd /tmp\nls -la\n```"
    assert cmd_output_fixer(cmd) == "cd /tmp\nls -la"


def test_cmd_output_fixer_indented_fence():
    assert cmd_output_fixer("  ```\nid\n```  ") == "id"


def test_cmd_output_fixer_trims_surrounding_whitespace():
    assert cmd_output_fixer("   ls -la   ") == "ls -la"
