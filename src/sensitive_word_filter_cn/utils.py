"""工具函数模块"""

from typing import List, Tuple, Dict
from pypinyin import lazy_pinyin, Style
import opencc


converter_s2t = opencc.OpenCC('s2t')
converter_t2s = opencc.OpenCC('t2s')


def normalize_text(text: str) -> Tuple[str, Dict[int, int]]:
    """规范化文本,移除干扰符号并保留位置映射"""
    noise_chars = set('!@#$%^&*()_+-=[]{}|;:\'",.<>?/~`\t\n\r ')
    normalized = []
    pos_map = {}

    for i, char in enumerate(text):
        if char not in noise_chars:
            pos_map[len(normalized)] = i
            normalized.append(char.lower())

    return ''.join(normalized), pos_map


def to_pinyin_variants(text: str) -> List[str]:
    """生成拼音变体。

    仅对包含至少两个汉字的词生成拼音变体：单字词的拼音（尤其是单个首字母）
    在普通英文文本中误报率过高，因此不参与匹配。拉丁文本原样返回空列表。
    """
    chinese_chars = [char for char in text if is_chinese_char(char)]
    if len(chinese_chars) < 2:
        return []

    variants = []

    # 全拼
    full_pinyin = ''.join(lazy_pinyin(text, style=Style.NORMAL))
    variants.append(full_pinyin)

    # 全拼带空格
    full_pinyin_space = ' '.join(lazy_pinyin(text, style=Style.NORMAL))
    variants.append(full_pinyin_space)

    # 首字母
    first_letters = ''.join(lazy_pinyin(text, style=Style.FIRST_LETTER))
    variants.append(first_letters)

    # 去重并保持顺序，避免同一个变体重复进入匹配层
    return list(dict.fromkeys(variants))


def to_traditional_simplified(text: str) -> Tuple[str, str]:
    """转换繁简体"""
    traditional = converter_s2t.convert(text)
    simplified = converter_t2s.convert(text)
    return traditional, simplified


def load_wordlist(file_path: str) -> List[str]:
    """从文件加载敏感词列表"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]


def is_chinese_char(char: str) -> bool:
    """判断是否为中文字符"""
    return '\u4e00' <= char <= '\u9fff'
