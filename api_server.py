#!/usr/bin/env python3
"""
维吾尔语 TTS API 服务 (带网页界面)
启动: python api_server.py
网页: http://localhost:5000
"""
import os
import io
import base64
import torch
import commons
import utils
from models import SynthesizerTrn
from scipy.io.wavfile import write
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# 维吾尔语字符映射
_pad = "_"
_punctuation = ",.!?;:\" "
_uyghur_letters = "ئابپتجچخدرزژسشغفقكگڭلمنھوۇۆۈۋېىيە"
symbols = [_pad] + list(_punctuation) + list(_uyghur_letters)
_symbol_to_id = {s: i for i, s in enumerate(symbols)}

net_g = None
hps = None
device = None

def load_model():
    global net_g, hps, device
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(script_dir, "uyghur_base.json")
    model_path = os.path.join(script_dir, "G_10000.pth")
    hps = utils.get_hparams_from_file(config_path)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net_g = SynthesizerTrn(
        len(symbols),
        hps.data.filter_length // 2 + 1,
        hps.train.segment_size // hps.data.hop_length,
        **hps.model
    ).to(device)
    net_g.eval()
    utils.load_checkpoint(model_path, net_g, None)
    print(f"模型加载完成，使用设备: {device}")

def text_to_sequence(text):
    return [_symbol_to_id[c] for c in text if c in _symbol_to_id]

def synthesize(text):
    text_norm = text_to_sequence(text)
    text_norm = commons.intersperse(text_norm, 0)
    text_norm = torch.LongTensor(text_norm).to(device).unsqueeze(0)
    text_lengths = torch.LongTensor([text_norm.size(1)]).to(device)
    with torch.no_grad():
        audio = net_g.infer(text_norm, text_lengths, noise_scale=0.667, noise_scale_w=0.8, length_scale=1)[0][0,0].cpu().float().numpy()
    return audio, hps.data.sampling_rate

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/tts", methods=["POST"])
def tts():
    try:
        data = request.get_json()
        text = data.get("text", "")
        if not text:
            return jsonify({"error": "缺少text参数"}), 400
        audio, sr = synthesize(text)
        buffer = io.BytesIO()
        write(buffer, sr, audio)
        buffer.seek(0)
        return send_file(buffer, mimetype="audio/wav", as_attachment=True, download_name="output.wav")
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/tts/base64", methods=["POST"])
def tts_base64():
    try:
        data = request.get_json()
        text = data.get("text", "")
        if not text:
            return jsonify({"error": "缺少text参数"}), 400
        audio, sr = synthesize(text)
        buffer = io.BytesIO()
        write(buffer, sr, audio)
        audio_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        return jsonify({"audio": audio_base64, "sample_rate": sr, "text": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "device": device})

if __name__ == "__main__":
    load_model()
    print("\n" + "="*50)
    print("维吾尔语 TTS 服务已启动!")
    print("="*50)
    print("网页界面: http://0.0.0.0:5000")
    print("API接口:  POST /tts, POST /tts/base64")
    print("="*50 + "\n")
    app.run(host="0.0.0.0", port=5000)
