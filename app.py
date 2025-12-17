"""
Text Correction API
Flask API để chỉnh sửa văn bản tiếng Việt sử dụng OpenAI GPT-4o-mini
Hỗ trợ xử lý text dài bằng cách cắt thành các đoạn nhỏ và nối lại
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI package not found. Install: pip install openai")

app = Flask(__name__)
CORS(app)  # Cho phép CORS để frontend có thể gọi API

# Global OpenAI client
_openai_client = None
_openai_api_key = None


def load_openai_client():
    """Load OpenAI client khi start server"""
    global _openai_client, _openai_api_key
    
    if not OPENAI_AVAILABLE:
        raise ImportError("OpenAI package không khả dụng. Cài đặt: pip install openai")
    
    # Lấy API key từ environment variable (.env file)
    _openai_api_key = os.getenv('OPENAI_API_KEY')
    
    if not _openai_api_key:
        raise ValueError("OpenAI API key không được tìm thấy. Set OPENAI_API_KEY trong file .env hoặc environment variable.")
    
    if _openai_client is None:
        print("Initializing OpenAI client...")
        try:
            _openai_client = OpenAI(api_key=_openai_api_key)
            print("✓ OpenAI client initialized successfully!")
        except Exception as e:
            print(f"✗ Failed to initialize OpenAI client: {e}")
            raise
    
    return _openai_client


def split_text_intelligently(text, max_length=120):
    """
    Cắt text thành các đoạn nhỏ một cách thông minh
    GIỮ NGUYÊN XUỐNG DÒNG: Track các đoạn trống để giữ format
    
    Args:
        text: Text cần cắt
        max_length: Độ dài tối đa mỗi đoạn (số ký tự, mặc định 120)
    
    Returns:
        List các đoạn text với marker cho xuống dòng
    """
    if not text or len(text) <= max_length:
        # Text ngắn, không cần cắt - trả về format đơn giản
        return [{'text': text, 'is_newline': False}] if text else []
    
    segments = []
    
    # Bước 1: Cắt theo đoạn (xuống dòng) - QUAN TRỌNG: Giữ track xuống dòng
    paragraphs = text.split('\n')
    
    for para_idx, para in enumerate(paragraphs):
        if not para.strip():
            # Đoạn trống (xuống dòng) - đánh dấu đặc biệt để giữ lại
            segments.append({'text': '', 'is_newline': True})
            continue
        
        # Bước 2: Nếu đoạn vẫn dài, cắt theo câu
        if len(para) > max_length:
            # Tách theo dấu câu: . ! ? 
            sentences = re.split(r'([.!?]\s+)', para)
            
            current_segment = ""
            for i in range(0, len(sentences), 2):
                sentence = sentences[i]
                punctuation = sentences[i + 1] if i + 1 < len(sentences) else ""
                full_sentence = sentence + punctuation
                
                # Nếu thêm câu này vượt quá max_length, lưu đoạn hiện tại và bắt đầu đoạn mới
                if len(current_segment) + len(full_sentence) > max_length and current_segment:
                    segments.append({'text': current_segment.strip(), 'is_newline': False})
                    current_segment = full_sentence
                else:
                    current_segment += full_sentence
            
            # Thêm đoạn cuối cùng
            if current_segment.strip():
                segments.append({'text': current_segment.strip(), 'is_newline': False})
        else:
            segments.append({'text': para, 'is_newline': False})
    
    # Bước 3: Nếu vẫn có đoạn quá dài, cắt theo từ
    final_segments = []
    for seg in segments:
        if seg.get('is_newline'):
            # Giữ nguyên marker xuống dòng
            final_segments.append(seg)
        elif len(seg['text']) <= max_length:
            final_segments.append(seg)
        else:
            # Cắt theo từ (khoảng trắng)
            words = seg['text'].split()
            current_segment = ""
            
            for word in words:
                if len(current_segment) + len(word) + 1 > max_length and current_segment:
                    final_segments.append({'text': current_segment.strip(), 'is_newline': False})
                    current_segment = word
                else:
                    if current_segment:
                        current_segment += " " + word
                    else:
                        current_segment = word
            
            if current_segment.strip():
                final_segments.append({'text': current_segment.strip(), 'is_newline': False})
    
    return final_segments


def correct_text_with_openai(text):
    """
    Chỉnh sửa text tiếng Việt sử dụng OpenAI GPT-4o-mini
    Gọi một lần cho toàn bộ text (không chia nhỏ)
    
    Args:
        text: Text cần chỉnh sửa (có thể dài, GPT-4o-mini xử lý được)
    
    Returns:
        Text đã được chỉnh sửa
    """
    if not text or not text.strip():
        return text
    
    try:
        client = load_openai_client()
        
        # Tính max_tokens dựa trên độ dài text (output thường dài hơn input một chút)
        text_length = len(text)
        # Ước tính: output có thể dài hơn 20-30% do thêm dấu
        estimated_output_length = int(text_length * 1.3)
        # GPT-4o-mini có thể xử lý đến 128k tokens, nhưng để an toàn dùng 16k
        max_tokens = min(16000, estimated_output_length + 1000)
        
        prompt = f"""Bạn là chuyên gia sửa CHÍNH TẢ tiếng Việt CHUẨN XÁC.
Nhiệm vụ: Sửa CHÍNH TẢ (dấu, từ sai, ngắt từ) trong văn bản OCR, giữ nguyên 100% layout và format.

QUY TẮC QUAN TRỌNG:
1. Sửa dấu tiếng Việt: "quyet dinh" → "quyết định", "phap luat" → "pháp luật", "hanh chinh" → "hành chính"
2. Sửa ngắt từ: "quyetdinh" → "quyết định", "vanban" → "văn bản", "toaan" → "tòa án"
3. GIỮ NGUYÊN 100%:
   - Xuống dòng (\n) - không thêm/bớt
   - Spacing giữa các từ
   - Số: "2024", "123", "01/01/2024"
   - Ký tự đặc biệt: "-", "+", "•", ":", ";", "(", ")", "[", "]"
   - Viết hoa đầu câu, tên riêng
   - Format và cấu trúc
4. KHÔNG được:
   - Thêm từ
   - Xóa từ
   - Paraphrase
   - Thay đổi nghĩa
   - Thay đổi thứ tự từ
   - Thêm/bớt dòng
   - Gộp/tách dòng

Văn bản cần sửa (giữ nguyên format xuống dòng và spacing):
{text}

Chỉ trả về text đã sửa chính tả, giữ nguyên 100% format, không giải thích gì thêm."""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Bạn là chuyên gia sửa chính tả tiếng Việt. Chỉ sửa lỗi chính tả (dấu, ngắt từ), giữ nguyên 100% format (xuống dòng, spacing, số, ký tự đặc biệt). KHÔNG thêm/xóa từ, KHÔNG paraphrase."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,  # Giảm temperature để chính xác hơn
            max_tokens=max_tokens
        )
        
        corrected_text = response.choices[0].message.content.strip()
        return corrected_text
        
    except Exception as e:
        print(f"⚠️  Lỗi khi gọi OpenAI API: {str(e)}")
        return text  # Trả về text gốc nếu lỗi


def correct_long_text(text, max_segment_length=120):
    """
    Xử lý text dài: GỌI GPT MỘT LẦN cho toàn bộ text (không chia nhỏ)
    GPT-4o-mini có thể xử lý text dài, không cần split
    
    Args:
        text: Text cần chỉnh sửa (có thể dài)
        max_segment_length: Không dùng nữa (giữ để tương thích)
    
    Returns:
        Text đã được chỉnh sửa
    """
    if not text or not text.strip():
        return text
    
    # Gọi GPT một lần cho toàn bộ text - NHANH và CHUẨN
    return correct_text_with_openai(text)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        client = load_openai_client()
        return jsonify({
            'status': 'ok',
            'model_loaded': client is not None,
            'model': 'gpt-4o-mini'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'model_loaded': False,
            'error': str(e)
        }), 503


@app.route('/correct', methods=['POST'])
def correct_text():
    """
    API endpoint để chỉnh sửa text
    Gọi GPT-4o-mini một lần cho toàn bộ text (không chia nhỏ)
    
    Request body (JSON):
    {
        "text": "text cần chỉnh sửa"
    }
    
    Response (JSON):
    {
        "success": true,
        "original_text": "...",
        "corrected_text": "..."
    }
    """
    try:
        # Kiểm tra OpenAI client đã load chưa
        try:
            client = load_openai_client()
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'OpenAI client chưa được khởi tạo: {str(e)}'
            }), 503
        
        # Lấy data từ request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Không có data trong request'
            }), 400
        
        text = data.get('text', '')
        
        if not text or not text.strip():
            return jsonify({
                'success': False,
                'error': 'Text không được để trống'
            }), 400
        
        # Xử lý text - gọi GPT một lần cho toàn bộ text
        corrected_text = correct_long_text(text)
        
        return jsonify({
            'success': True,
            'original_text': text,
            'corrected_text': corrected_text
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Lỗi khi xử lý: {str(e)}'
        }), 500


@app.route('/correct/batch', methods=['POST'])
def correct_batch():
    """
    API endpoint để chỉnh sửa nhiều text cùng lúc
    Mỗi text được gọi GPT một lần (không chia nhỏ)
    
    Request body (JSON):
    {
        "texts": ["text 1", "text 2", "text 3"]
    }
    
    Response (JSON):
    {
        "success": true,
        "results": [
            {
                "original": "...",
                "corrected": "..."
            },
            ...
        ]
    }
    """
    try:
        # Kiểm tra OpenAI client đã load chưa
        try:
            client = load_openai_client()
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'OpenAI client chưa được khởi tạo: {str(e)}'
            }), 503
        
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Không có data trong request'
            }), 400
        
        texts = data.get('texts', [])
        
        if not texts or not isinstance(texts, list):
            return jsonify({
                'success': False,
                'error': 'texts phải là một mảng'
            }), 400
        
        results = []
        for text in texts:
            if text and text.strip():
                # Gọi GPT một lần cho mỗi text
                corrected = correct_long_text(text)
                results.append({
                    'original': text,
                    'corrected': corrected
                })
            else:
                results.append({
                    'original': text,
                    'corrected': text
                })
        
        return jsonify({
            'success': True,
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Lỗi khi xử lý: {str(e)}'
        }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("Starting Text Correction API (OpenAI GPT-4o-mini)")
    print("=" * 60)
    print()
    
    # Load OpenAI client khi start server
    try:
        load_openai_client()
        print("✓ OpenAI client ready!")
    except Exception as e:
        print(f"✗ Failed to initialize OpenAI client: {e}")
        print("💡 Make sure OPENAI_API_KEY is set in .env file or environment variable")
        print("   Create a .env file with: OPENAI_API_KEY=your-api-key")
        print()
        print("Server will start but /correct endpoints will return error")
        # Không exit, để server vẫn chạy (có thể set API key sau)
    
    print()
    print("API Endpoints:")
    print("  GET  /health          - Health check")
    print("  POST /correct         - Chỉnh sửa một text")
    print("  POST /correct/batch   - Chỉnh sửa nhiều text")
    print()
    print("Model: OpenAI GPT-4o-mini")
    print("Starting server on http://localhost:5001")
    print("=" * 60)
    print()
    
    # Chạy server
    app.run(host='0.0.0.0', port=5001, debug=False)

