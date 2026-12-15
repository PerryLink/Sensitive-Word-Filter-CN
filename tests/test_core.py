"""核心功能测试"""

import pytest
from sensitive_word_filter_cn import SensitiveWordFilter


def test_basic_filter():
    """测试基本过滤功能"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert filter_obj.contains("你是个傻瓜")
    assert filter_obj.filter("你是个傻瓜") == "你是个**"


def test_pinyin_variant():
    """测试拼音变体检测"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert filter_obj.contains("你是个shagua")
    assert filter_obj.filter("你是个shagua") == "你是个******"
    assert filter_obj.contains("你是个sg")
    assert filter_obj.contains("你是个sha gua")


def test_pinyin_variants_do_not_match_inside_english_words():
    """拼音首字母不应命中英文单词内部"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert not filter_obj.contains("msg")
    assert filter_obj.filter("msg") == "msg"
    assert not filter_obj.contains("messages")


def test_single_char_word_does_not_match_english_letters():
    """单字敏感词不应通过单字母拼音变体误杀英文文本"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("杀")

    assert not filter_obj.contains("simple test")
    assert filter_obj.filter("simple test") == "simple test"


def test_symbol_interference():
    """测试符号干扰处理"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert filter_obj.contains("你是个傻*瓜")
    assert filter_obj.filter("你是个傻*瓜") == "你是个***"


def test_traditional_simplified():
    """测试繁简体转换"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    # 简体检测繁体
    assert filter_obj.contains("你是個傻瓜")


def test_find_all():
    """测试查找所有敏感词"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_words(["傻瓜", "笨蛋"])

    matches = filter_obj.find_all("你是个傻瓜和笨蛋")
    assert len(matches) == 2
    assert matches[0].word == "傻瓜"
    assert matches[1].word == "笨蛋"


def test_empty_text():
    """测试空文本"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert not filter_obj.contains("")
    assert filter_obj.filter("") == ""


def test_multi_char_replacement_inserted_once():
    """多字符替换串应按匹配区间整体替换，而不是按长度重复"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert filter_obj.filter("你是个傻瓜", replacement="[X]") == "你是个[X]"
    assert filter_obj.filter("傻瓜", replacement="##") == "##"


def test_single_char_replacement_still_masks_by_length():
    """单字符替换符保持按匹配长度遮盖的默认行为"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    assert filter_obj.filter("你是个傻瓜") == "你是个**"


def test_find_all_includes_pinyin_spans():
    """find_all 返回的拼音匹配应带原始文本位置"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    matches = filter_obj.find_all("你是个shagua")
    assert len(matches) == 1
    assert matches[0].word == "傻瓜"
    assert matches[0].start == 3
    assert matches[0].end == 9


def test_no_match():
    """测试无匹配"""
    filter_obj = SensitiveWordFilter()
    filter_obj.add_word("傻瓜")

    text = "你好世界"
    assert not filter_obj.contains(text)
    assert filter_obj.filter(text) == text


def test_batch_add():
    """测试批量添加"""
    filter_obj = SensitiveWordFilter()
    words = ["傻瓜", "笨蛋", "白痴"]
    filter_obj.add_words(words)

    assert filter_obj.get_stats()['word_count'] == 3
