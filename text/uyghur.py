import re

# 维吾尔语字母表和符号（与配置文件中的 symbols 保持一致）
_pad = "_"
_punctuation = ",.!?;:\" "
_uyghur_letters = "ئابپتجچخدرزژسشغفقكگڭلمنھوۇۆۈۋېىيە"

# 所有符号
symbols = [_pad] + list(_punctuation) + list(_uyghur_letters)

# 符号到ID的映射
_symbol_to_id = {s: i for i, s in enumerate(symbols)}
_id_to_symbol = {i: s for i, s in enumerate(symbols)}

def uyghur_cleaners(text):
    """清理维吾尔语文本"""
    text = text.strip()
    # 替换一些常见变体
    text = re.sub(r"[،]", ",", text)
    text = re.sub(r"[؟]", "?", text)
    text = re.sub(r"[؛]", ";", text)
    return text

def text_to_sequence(text, cleaner_names):
    """将维吾尔语文本转换为ID序列"""
    text = uyghur_cleaners(text)
    sequence = []
    for char in text:
        if char in _symbol_to_id:
            sequence.append(_symbol_to_id[char])
    return sequence

def cleaned_text_to_sequence(cleaned_text):
    """已清理文本转换为序列"""
    sequence = []
    for char in cleaned_text:
        if char in _symbol_to_id:
            sequence.append(_symbol_to_id[char])
    return sequence

def sequence_to_text(sequence):
    """将ID序列转换为文本"""
    return "".join([_id_to_symbol.get(i, "") for i in sequence])
