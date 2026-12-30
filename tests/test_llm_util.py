from hackingBuddyGPT.utils.llm_util import cmd_output_fixer, remove_wrapping_characters

WRAPPERS = "`'\""


class TestRemoveWrappingCharacters:
    def test_strips_a_real_wrapping_pair(self):
        assert remove_wrapping_characters("`ls -la`", WRAPPERS) == "ls -la"
        assert remove_wrapping_characters("'ls -la'", WRAPPERS) == "ls -la"
        assert remove_wrapping_characters('"ls -la"', WRAPPERS) == "ls -la"

    def test_strips_nested_wrapping_pairs(self):
        assert remove_wrapping_characters('`"ls"`', WRAPPERS) == "ls"
        assert remove_wrapping_characters("\"'ls'\"", WRAPPERS) == "ls"

    def test_leaves_unwrapped_commands_untouched(self):
        assert remove_wrapping_characters("ls -la", WRAPPERS) == "ls -la"
        assert remove_wrapping_characters('echo "hi" "bye"', WRAPPERS) == 'echo "hi" "bye"'

    def test_does_not_strip_when_ends_are_not_a_wrapping_pair(self):
        # The two ends share a character but are not an actual wrapper around the
        # whole command; stripping them would corrupt a valid command.
        assert remove_wrapping_characters("'a' && 'b'", WRAPPERS) == "'a' && 'b'"
        assert remove_wrapping_characters("`id`; `whoami`", WRAPPERS) == "`id`; `whoami`"

    def test_short_strings_are_returned_unchanged(self):
        assert remove_wrapping_characters("", WRAPPERS) == ""
        assert remove_wrapping_characters("'", WRAPPERS) == "'"

    def test_only_listed_wrapper_characters_are_stripped(self):
        # Parentheses are not in the wrapper set, so they must be preserved.
        assert remove_wrapping_characters("(ls)", WRAPPERS) == "(ls)"


class TestCmdOutputFixer:
    def test_unwraps_triple_backtick_code_fence(self):
        assert cmd_output_fixer("```\nls -la\n```") == "ls -la"

    def test_unwraps_triple_tilde_code_fence(self):
        assert cmd_output_fixer("~~~\nls -la\n~~~") == "ls -la"

    def test_strips_leading_shell_prompt(self):
        assert cmd_output_fixer("$ ls -la") == "ls -la"

    def test_strips_surrounding_whitespace_and_quotes(self):
        assert cmd_output_fixer("  'ls -la'  ") == "ls -la"

    def test_preserves_valid_command_that_is_not_wrapped(self):
        # Regression guard: a command that merely starts and ends with the same
        # quote must survive cmd_output_fixer intact.
        assert cmd_output_fixer("'a' && 'b'") == "'a' && 'b'"
