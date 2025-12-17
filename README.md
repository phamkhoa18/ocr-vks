# ProtonX Legal Text Correction

Mô hình chỉnh sửa văn bản pháp lý tiếng Việt chuyên dụng, được tối ưu hóa để sửa lỗi OCR từ PaddleOCR.

**Model**: `protonx-models/distilled-protonx-legal-tc`  
**Source**: [Hugging Face](https://huggingface.co/protonx-models/distilled-protonx-legal-tc)

## Tính năng

- Sửa lỗi OCR: thiếu dấu, sai phân đoạn từ, nhận dạng sai thuật ngữ pháp lý
- Chuyên biệt cho văn bản pháp lý tiếng Việt
- Chạy trên CPU (không cần GPU)
- ROUGE-L: 96.30 trên dataset validation

## Cài đặt

### 1. Tạo virtual environment và cài đặt dependencies

Chạy file batch script:
```bash
setup_venv.bat
```

Hoặc thủ công:
```bash
# Tạo venv
python -m venv venv

# Kích hoạt venv (Windows)
venv\Scripts\activate.bat

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Cấu hình API Key

Tạo file `.env` trong thư mục `ocr-protonx` với nội dung:
```env
OPENAI_API_KEY=your-openai-api-key-here
```

**Lưu ý**: File `.env` đã được thêm vào `.gitignore` để bảo mật API key của bạn.

### 2. Chạy test script

```bash
run.bat
```

Hoặc thủ công:
```bash
# Kích hoạt venv
venv\Scripts\activate.bat

# Chạy script
python protonx_text_correction.py
```

## Sử dụng

### Cách 1: Sử dụng trực tiếp trong code Python

```python
from protonx_text_correction import ProtonXTextCorrection

# Khởi tạo model (lần đầu sẽ download model từ Hugging Face)
corrector = ProtonXTextCorrection()

# Sửa một đoạn text
text = "can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien."
corrected = corrector.correct_text(text)
print(corrected)
# Output: "căn cứ bộ luật lao động 2019 và các văn bản hướng dẫn thực hiện."

# Sửa nhiều đoạn text
texts = ["text 1", "text 2", "text 3"]
corrected_texts = corrector.correct_batch(texts)
```

### Cách 2: Sử dụng API (Khuyến nghị cho production)

#### Khởi động API Server

```bash
# Cách 1: Dùng batch script
run_api.bat

# Cách 2: Thủ công
.\venv\Scripts\activate.bat
python app.py
```

API sẽ chạy tại: `http://localhost:5001`

#### Sử dụng API

**POST** `/correct` - Chỉnh sửa một text (tự động xử lý text dài)

```bash
curl -X POST http://localhost:5001/correct \
  -H "Content-Type: application/json" \
  -d '{"text": "can cu bo luat lao dong 2019"}'
```

**POST** `/correct/batch` - Chỉnh sửa nhiều text

```bash
curl -X POST http://localhost:5001/correct/batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["text 1", "text 2"]}'
```

**JavaScript example:**
```javascript
const response = await fetch('http://localhost:5001/correct', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien.'
  })
});

const result = await response.json();
console.log(result.corrected_text);
```

Xem chi tiết tại [API_USAGE.md](API_USAGE.md)

#### Test API

```bash
python test_api.py
```

## Tính năng xử lý text dài

API tự động xử lý text dài bằng cách:
1. **Cắt theo đoạn** (xuống dòng)
2. **Cắt theo câu** (dấu `. ! ?`)
3. **Cắt theo từ** (nếu vẫn dài)
4. **Xử lý từng đoạn** qua model
5. **Nối lại** với khoảng trắng và xuống dòng phù hợp

Bạn có thể điều chỉnh `max_segment_length` (mặc định: 120 ký tự) khi gọi API.

## Tham số

- `num_beams`: Số beams cho beam search (mặc định: 10)
- `max_new_tokens`: Số tokens tối đa để generate (mặc định: 160)
- `max_segment_length`: Độ dài tối đa mỗi đoạn khi cắt text dài (mặc định: 120)

## Lưu ý

- Model sẽ được download tự động từ Hugging Face lần đầu chạy
- Model chạy trên CPU (không cần GPU)
- Model được tối ưu cho văn bản pháp lý tiếng Việt
- Không paraphrase hay rewrite, chỉ sửa lỗi OCR

## Requirements

Xem `requirements.txt` để biết danh sách dependencies.

## License

Model được phát hành dưới ProtonX Text Correction Model License (v1.3-NC).

