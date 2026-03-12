#!/usr/bin/env python3
"""
维吾尔语 TTS 语音合成工具
用法: python tts.py "你要合成的维吾尔语文本" output.wav
"""
import sys
import os

import torch
import commons
import utils
from models import SynthesizerTrn
from scipy.io.wavfile import write

# 维吾尔语字符映射
_pad = "_"
_punctuation = ",.!?;:\" "
_uyghur_letters = "ئابپتجچخدرزژسشغفقكگڭلمنھوۇۆۈۋېىيە"
symbols = [_pad] + list(_punctuation) + list(_uyghur_letters)
_symbol_to_id = {s: i for i, s in enumerate(symbols)}

def text_to_sequence(text):
    return [_symbol_to_id[c] for c in text if c in _symbol_to_id]

def synthesize(text, output_path="output.wav"):
    # 加载配置
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(script_dir, "uyghur_base.json")
    model_path = os.path.join(script_dir, "G_10000.pth")
    
    hps = utils.get_hparams_from_file(config_path)
    
    # 加载模型
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net_g = SynthesizerTrn(
        len(symbols),
        hps.data.filter_length // 2 + 1,
        hps.train.segment_size // hps.data.hop_length,
        **hps.model
    ).to(device)
    net_g.eval()
    utils.load_checkpoint(model_path, net_g, None)
    
    # 文本转序列
    text_norm = text_to_sequence(text)
    text_norm = commons.intersperse(text_norm, 0)
    text_norm = torch.LongTensor(text_norm).to(device).unsqueeze(0)
    text_lengths = torch.LongTensor([text_norm.size(1)]).to(device)
    
    # 生成语音
    with torch.no_grad():
        audio = net_g.infer(text_norm, text_lengths, noise_scale=0.667, noise_scale_w=0.8, length_scale=1)[0][0,0].cpu().float().numpy()
    
    write(output_path, hps.data.sampling_rate, audio)
    print(f"音频已保存: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python tts.py \"维吾尔语文本\" [输出文件.wav]")
        print("示例: python tts.py \"ياخشىمۇسىز\" hello.wav")
        sys.exit(1)
    
    text = sys.argv[1]
    output = sys.argv[2] if len(sys.argv) > 2 else "output.wav"
    synthesize(text, output)
