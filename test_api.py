"""
Test script cho ProtonX Text Correction API
Chạy script này để test API sau khi server đã start
"""

import requests
import json

API_URL = "http://localhost:5001"


def test_health():
    """Test health endpoint"""
    print("=" * 60)
    print("Test 1: Health Check")
    print("=" * 60)
    try:
        response = requests.get(f"{API_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        print()
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        print()
        return False


def test_correct_simple():
    """Test correct endpoint với text ngắn"""
    print("=" * 60)
    print("Test 2: Correct Text (ngắn)")
    print("=" * 60)
    try:
        data = {
            "text": "can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien."
        }
        response = requests.post(f"{API_URL}/correct", json=data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Original:  {result.get('original_text', '')}")
        print(f"Corrected:  {result.get('corrected_text', '')}")
        print(f"Segments:   {result.get('segments_processed', 0)}")
        print()
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        print()
        return False


def test_correct_long():
    """Test correct endpoint với text dài"""
    print("=" * 60)
    print("Test 3: Correct Text (dài - sẽ tự động cắt)")
    print("=" * 60)
    try:
        long_text = """2.Báo vé an ninh mang là phòng ngìaphát hiēn,ngǎn chǎn xù ly hành vi xâm phạm an ninh mạng. 
        Căn cứ vào Luật An ninh mạng năm 2018 và các văn bản hướng dẫn thi hành, cơ quan có thẩm quyền 
        sẽ tiến hành xử lý các hành vi vi phạm theo quy định của pháp luật. 
        Quyết định này có hiệu lực kể từ ngày ký và được công bố công khai trên trang thông tin điện tử."""
        
        data = {
            "text": long_text,
            "max_segment_length": 120
        }
        response = requests.post(f"{API_URL}/correct", json=data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Original length:  {len(result.get('original_text', ''))} characters")
        print(f"Corrected length: {len(result.get('corrected_text', ''))} characters")
        print(f"Segments processed: {result.get('segments_processed', 0)}")
        print()
        print("Original:")
        print(result.get('original_text', '')[:200] + "...")
        print()
        print("Corrected:")
        print(result.get('corrected_text', '')[:200] + "...")
        print()
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        print()
        return False


def test_correct_batch():
    """Test batch correct endpoint"""
    print("=" * 60)
    print("Test 4: Batch Correct")
    print("=" * 60)
    try:
        data = {
            "texts": [
                "can cu bo luat lao dong 2019",
                "quyet dinh ve viec giai quyet khieu nai to cao",
                "2.Báo vé an ninh mang là phòng ngìaphát hiēn,ngǎn chǎn xù ly hành vi"
            ]
        }
        response = requests.post(f"{API_URL}/correct/batch", json=data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Number of results: {len(result.get('results', []))}")
        print()
        for i, item in enumerate(result.get('results', []), 1):
            print(f"Text {i}:")
            print(f"  Original:  {item.get('original', '')}")
            print(f"  Corrected: {item.get('corrected', '')}")
            print()
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        print()
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("ProtonX Text Correction API - Test Suite")
    print("=" * 60)
    print()
    print("Make sure the API server is running on http://localhost:5001")
    print("Run: python app.py or run_api.bat")
    print()
    
    input("Press Enter to start tests...")
    print()
    
    results = []
    results.append(("Health Check", test_health()))
    results.append(("Correct Simple", test_correct_simple()))
    results.append(("Correct Long", test_correct_long()))
    results.append(("Batch Correct", test_correct_batch()))
    
    print("=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:20} {status}")
    print("=" * 60)


if __name__ == "__main__":
    main()

