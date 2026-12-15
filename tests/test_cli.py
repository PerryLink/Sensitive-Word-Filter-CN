"""CLI测试"""

from click.testing import CliRunner
from sensitive_word_filter_cn.cli import main
import tempfile
import os


def test_filter_command():
    """测试filter命令"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("傻瓜\n笨蛋\n")
        wordlist_path = f.name

    try:
        result = runner.invoke(main, ['filter', '你是个傻瓜', '-w', wordlist_path])
        assert result.exit_code == 0
        assert '**' in result.output
    finally:
        os.unlink(wordlist_path)


def test_find_command():
    """测试find命令"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("傻瓜\n")
        wordlist_path = f.name

    try:
        result = runner.invoke(main, ['find', '你是个傻瓜', '-w', wordlist_path])
        assert result.exit_code == 0
    finally:
        os.unlink(wordlist_path)


def test_filter_command_escapes_rich_markup():
    """用户输入中的 Rich 标记不应导致 CLI 崩溃或被吞掉"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("敏感\n")
        wordlist_path = f.name

    try:
        result = runner.invoke(main, ['filter', '正常[/red]文本', '-w', wordlist_path])
        assert result.exit_code == 0
        assert '正常[/red]文本' in result.output
    finally:
        os.unlink(wordlist_path)


def test_find_command_escapes_rich_markup():
    """find 的高亮输出应原样保留用户文本中的 Rich 标记"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("敏感\n")
        wordlist_path = f.name

    try:
        result = runner.invoke(
            main, ['find', '敏感[/red]文本', '-w', wordlist_path, '--highlight']
        )
        assert result.exit_code == 0
        assert '敏感[/red]文本' in result.output
    finally:
        os.unlink(wordlist_path)


def test_find_highlight_option_changes_output():
    """--highlight 应实际生效"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("敏感\n")
        wordlist_path = f.name

    try:
        plain = runner.invoke(main, ['find', '一段敏感文本', '-w', wordlist_path])
        highlighted = runner.invoke(
            main, ['find', '一段敏感文本', '-w', wordlist_path, '--highlight']
        )
        assert plain.exit_code == 0
        assert highlighted.exit_code == 0
        assert plain.output != highlighted.output
    finally:
        os.unlink(wordlist_path)


def test_benchmark_command():
    """测试benchmark命令"""
    runner = CliRunner()

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("傻瓜\n")
        wordlist_path = f.name

    try:
        result = runner.invoke(main, ['benchmark', '-w', wordlist_path])
        assert result.exit_code == 0
    finally:
        os.unlink(wordlist_path)
