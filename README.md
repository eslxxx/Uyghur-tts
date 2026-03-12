# 维吾尔语 TTS 语音合成 API

## 安装依赖
```bash
pip install -r requirements.txt
```

## 启动服务
```bash
python api_server.py
```

服务启动后监听 `http://0.0.0.0:5000`

## API 接口

### 1. 生成语音（返回WAV文件）
```bash
curl -X POST http://localhost:5000/tts \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"ياخشىمۇسىز\"}" \
  --output output.wav
```

### 2. 生成语音（返回Base64）
```bash
curl -X POST http://localhost:5000/tts/base64 \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"ياخشىمۇسىز\"}"
```

返回:
```json
{
  "audio": "base64编码的音频数据",
  "sample_rate": 22050,
  "text": "ياخشىمۇسىز"
}
```

### 3. 健康检查
```bash
curl http://localhost:5000/health
```

## 在App中调用示例

### JavaScript/前端
```javascript
fetch("http://your-server:5000/tts/base64", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({text: "ياخشىمۇسىز"})
})
.then(res => res.json())
.then(data => {
  const audio = new Audio("data:audio/wav;base64," + data.audio);
  audio.play();
});
```

### Python
```python
import requests

resp = requests.post("http://your-server:5000/tts", 
  json={"text": "ياخشىمۇسىز"})

with open("output.wav", "wb") as f:
  f.write(resp.content)
```

### Android (Kotlin)
```kotlin
val json = JSONObject().put("text", "ياخشىمۇسىز")
val request = Request.Builder()
  .url("http://your-server:5000/tts")
  .post(json.toString().toRequestBody("application/json".toMediaType()))
  .build()
```

## 注意事项
- 需要GPU运行更快，CPU也可以但较慢
- 默认端口5000，可在代码中修改
- 支持跨域访问(CORS)
