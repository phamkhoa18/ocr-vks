"""
ProtonX Legal Text Correction Model
Model: protonx-models/distilled-protonx-legal-tc
Optimized for fixing PaddleOCR text errors in Vietnamese legal documents
"""

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import sys
import os


class ProtonXTextCorrection:
    def __init__(self, model_path="protonx-models/distilled-protonx-legal-tc"):
        """
        Initialize the ProtonX Legal Text Correction model
        
        Args:
            model_path: Hugging Face model path or local path
        """
        print(f"Loading ProtonX Legal Text Correction model: {model_path}")
        print("This may take a few minutes on first run (downloading model)...")
        
        # Force CPU usage
        self.device = torch.device("cpu")
        print(f"Using device: {self.device}")
        
        try:
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
            self.model.to(self.device)
            self.model.eval()
            
            print("✓ Model loaded successfully!")
            print(f"✓ Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def correct_text(self, text, num_beams=10, max_new_tokens=160):
        """
        Correct Vietnamese legal text (especially OCR errors)
        
        Args:
            text: Input text to correct
            num_beams: Number of beams for beam search (default: 10)
            max_new_tokens: Maximum number of tokens to generate (default: 160)
        
        Returns:
            Corrected text
        """
        if not text or not text.strip():
            return text
        
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=160
            ).to(self.device)
            
            # Generate corrected text
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    num_beams=num_beams,
                    max_new_tokens=max_new_tokens,
                    length_penalty=1.0,
                    early_stopping=True,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                )
            
            # Decode output
            result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return result
            
        except Exception as e:
            print(f"Error during text correction: {e}")
            return text  # Return original text on error
    
    def correct_batch(self, texts, num_beams=10, max_new_tokens=160):
        """
        Correct multiple texts in batch
        
        Args:
            texts: List of texts to correct
            num_beams: Number of beams for beam search
            max_new_tokens: Maximum number of tokens to generate
        
        Returns:
            List of corrected texts
        """
        results = []
        for text in texts:
            corrected = self.correct_text(text, num_beams, max_new_tokens)
            results.append(corrected)
        return results


def main():
    """Example usage"""
    print("=" * 60)
    print("ProtonX Legal Text Correction - Test Script")
    print("=" * 60)
    print()
    
    # Initialize model
    try:
        corrector = ProtonXTextCorrection()
    except Exception as e:
        print(f"Failed to initialize model: {e}")
        sys.exit(1)
    
    # Test examples
    test_examples = [
        "can cu bo luat lao dong 2019 va cac van ban huong dan thuc hien.",
        "2.Báo vé an ninh mang là phòng ngìaphát hiēn,ngǎn chǎn xù ly hành vi",
        "quyet dinh ve viec giai quyet khieu nai to cao",
    ]
    
    print("\n" + "=" * 60)
    print("Testing text correction:")
    print("=" * 60)
    print()
    
    for i, text in enumerate(test_examples, 1):
        print(f"Example {i}:")
        print(f"  Input:  {text}")
        corrected = corrector.correct_text(text)
        print(f"  Output: {corrected}")
        print("-" * 60)
    
    print("\n✓ All tests completed!")


if __name__ == "__main__":
    main()

