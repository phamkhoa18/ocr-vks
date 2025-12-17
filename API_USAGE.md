# ProtonX Text Correction API - Hướng dẫn sử dụng

## Khởi động API Server

```bash
# Cách 1: Dùng batch script
run_api.bat

# Cách 2: Thủ công
cd ocr-protonx
.\venv\Scripts\activate.bat
python app.py
```

API sẽ chạy tại: `http://localhost:5001`

## API Endpoints

### 1. Health Check

**GET** `/health`

Kiểm tra trạng thái server và model.

**Response:**
```json
{
  "status": "ok",
  "model_loaded": true
}
```

---

### 2. Chỉnh sửa một text

**POST** `/correct`

Chỉnh sửa một đoạn text. Tự động cắt text dài thành các đoạn nhỏ, xử lý từng đoạn, rồi nối lại.

**Request Body:**
```json
{
  "text": "can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien.",
  "max_segment_length": 120
}
```

**Parameters:**
- `text` (required): Text cần chỉnh sửa
- `max_segment_length` (optional): Độ dài tối đa mỗi đoạn (mặc định: 120 ký tự)

**Response:**
```json
{
  "success": true,
  "original_text": "can cu bo luat lao dong 2019...",
  "corrected_text": "căn cứ bộ luật lao động 2019...",
  "segments_processed": 3
}
```

**Ví dụ với cURL:**
```bash
curl -X POST http://localhost:5001/correct \
  -H "Content-Type: application/json" \
  -d '{
    "text": "can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien."
  }'
```

**Ví dụ với JavaScript (fetch):**
```javascript
const response = await fetch('http://localhost:5001/correct', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    text: 'can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien.'
  })
});

const result = await response.json();
console.log(result.corrected_text);
```

---

### 3. Chỉnh sửa nhiều text (batch)

**POST** `/correct/batch`

Chỉnh sửa nhiều text cùng lúc.

**Request Body:**
```json
{
  "texts": [
    "text 1",
    "text 2",
    "text 3"
  ],
  "max_segment_length": 120
}
```

**Parameters:**
- `texts` (required): Mảng các text cần chỉnh sửa
- `max_segment_length` (optional): Độ dài tối đa mỗi đoạn (mặc định: 120)

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "original": "text 1",
      "corrected": "text 1 đã chỉnh sửa",
      "segments_processed": 1
    },
    {
      "original": "text 2",
      "corrected": "text 2 đã chỉnh sửa",
      "segments_processed": 2
    }
  ]
}
```

---

## Cơ chế xử lý text dài

API tự động xử lý text dài bằng cách:

1. **Cắt theo đoạn** (xuống dòng `\n`)
2. **Cắt theo câu** (dấu `. ! ?`)
3. **Cắt theo từ** (nếu vẫn dài)
4. **Xử lý từng đoạn** qua model
5. **Nối lại** với khoảng trắng và xuống dòng phù hợp

Ví dụ:
```
Input: "Câu 1. Câu 2 rất dài... Câu 3."

Sẽ được cắt thành:
- "Câu 1."
- "Câu 2 rất dài..."
- "Câu 3."

Sau khi xử lý, nối lại thành:
"Câu 1. Câu 2 rất dài... Câu 3."
```

## Test API

Chạy script test:
```bash
python test_api.py
```

Hoặc test thủ công với các ví dụ trên.

## Lưu ý

- Model sẽ được load khi start server (lần đầu có thể mất vài phút để download)
- API chạy trên CPU (không cần GPU)
- Text dài sẽ tự động được cắt và xử lý
- Giới hạn `max_segment_length` nên đặt khoảng 100-120 để đảm bảo chất lượng

