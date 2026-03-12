import re

def uyghur_cleaners(text):
    """清理维吾尔语文本"""
    text = text.strip()
    text = re.sub(r"[،]", ",", text)
    text = re.sub(r"[؟]", "?", text)
    text = re.sub(r"[؛]", ";", text)
    return text
