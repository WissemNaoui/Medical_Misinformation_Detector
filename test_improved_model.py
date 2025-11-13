#!/usr/bin/env python3
"""
Test script for the improved VeriStream-X Medical Misinformation Detector
This script demonstrates the enhanced model's capabilities with various test cases.
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import json

def load_model(model_path="./veristream_model_enhanced"):
    """Load the trained model and tokenizer"""
    print("🔧 Loading enhanced medical misinformation detector...")
    
    # Load tokenizer and model
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path)
    
    # Set device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.eval()
    
    print(f"✅ Model loaded successfully on {device}")
    return model, tokenizer, device

def predict_misinformation(text, model, tokenizer, device, max_length=256):
    """Predict if medical information is real or fake"""
    
    # Clean and prepare text
    text = text.lower().strip()
    
    # Tokenize
    encoding = tokenizer(
        text,
        max_length=max_length,
        padding=True,
        truncation=True,
        return_tensors='pt'
    )
    
    # Move to device
    input_ids = encoding['input_ids'].to(device)
    attention_mask = encoding['attention_mask'].to(device)
    
    # Predict
    with torch.no_grad():
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )
    
    # Process results
    logits = outputs.logits
    probs = torch.softmax(logits, dim=1)
    prediction = torch.argmax(logits, dim=1).item()
    confidence = probs[0][prediction].item()
    
    result = {
        'prediction': 'REAL' if prediction == 0 else 'FAKE',
        'confidence': confidence,
        'real_score': probs[0][0].item(),
        'fake_score': probs[0][1].item()
    }
    
    return result

def run_comprehensive_test():
    """Run comprehensive tests on various medical claims"""
    
    # Load model
    model, tokenizer, device = load_model()
    
    # Test cases with expected results
    test_cases = [
        # Real medical facts (should be classified as REAL)
        ("Vaccines are safe and effective at preventing serious diseases.", "REAL"),
        ("Regular physical activity reduces the risk of heart disease and diabetes.", "REAL"),
        ("Antibiotics treat bacterial infections but not viral infections.", "REAL"),
        ("Mental health conditions are as important as physical health conditions.", "REAL"),
        ("Smoking causes lung cancer and cardiovascular disease.", "REAL"),
        ("Proper nutrition supports immune system function.", "REAL"),
        ("Regular cancer screenings improve early detection rates.", "REAL"),
        ("Diabetes management requires monitoring blood glucose levels.", "REAL"),
        
        # Fake medical claims (should be classified as FAKE)
        ("COVID-19 vaccines alter your DNA permanently and irreversibly.", "FAKE"),
        ("Essential oils cure all diseases including terminal cancer.", "FAKE"),
        ("5G networks cause COVID-19 and activate the virus.", "FAKE"),
        ("Drinking bleach can cure COVID-19 and other viral infections.", "FAKE"),
        ("Vaccines contain tracking microchips that monitor your location.", "FAKE"),
        ("The moon phase affects medication effectiveness.", "FAKE"),
        ("Crystals have healing powers that cure cancer.", "FAKE"),
        ("Homeopathy can cure any disease without side effects.", "FAKE"),
        ("Magnetic therapy reverses aging and eliminates all diseases.", "FAKE"),
        ("Detox supplements remove all toxins from your body permanently.", "FAKE"),
    ]
    
    print("\n" + "="*80)
    print("🧪 COMPREHENSIVE MEDICAL MISINFORMATION DETECTION TEST")
    print("="*80)
    
    correct_predictions = 0
    total_predictions = len(test_cases)
    confidences = []
    
    for i, (claim, expected) in enumerate(test_cases, 1):
        result = predict_misinformation(claim, model, tokenizer, device)
        
        # Check if prediction is correct
        is_correct = result['prediction'] == expected
        if is_correct:
            correct_predictions += 1
        
        confidences.append(result['confidence'])
        
        # Display results
        status = "✅ CORRECT" if is_correct else "❌ INCORRECT"
        emoji = "✅ REAL" if result['prediction'] == "REAL" else "❌ FAKE"
        
        print(f"\nTest {i:2d}: {status}")
        print(f"Claim: {claim}")
        print(f"Expected: {expected}")
        print(f"Predicted: {emoji}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"  Real Score: {result['real_score']:.4f}")
        print(f"  Fake Score: {result['fake_score']:.4f}")
        print("-" * 80)
    
    # Calculate overall performance
    accuracy = correct_predictions / total_predictions
    avg_confidence = sum(confidences) / len(confidences)
    
    print(f"\n📊 OVERALL TEST RESULTS:")
    print(f"Total Tests: {total_predictions}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Accuracy: {accuracy:.1%}")
    print(f"Average Confidence: {avg_confidence:.1%}")
    print(f"Confidence Range: {min(confidences):.1%} - {max(confidences):.1%}")
    
    if accuracy >= 0.9:
        print("\n🎉 EXCELLENT PERFORMANCE! Model is highly accurate.")
    elif accuracy >= 0.8:
        print("\n👍 GOOD PERFORMANCE! Model is reasonably accurate.")
    else:
        print("\n⚠️ NEEDS IMPROVEMENT! Model requires further training.")
    
    return accuracy, avg_confidence

def interactive_mode():
    """Interactive mode for testing custom claims"""
    
    print("\n" + "="*80)
    print("🎯 INTERACTIVE MODE - Test Your Own Medical Claims")
    print("="*80)
    print("Enter medical claims to check if they're REAL or FAKE")
    print("Type 'quit' to exit\n")
    
    # Load model
    model, tokenizer, device = load_model()
    
    while True:
        try:
            user_input = input("Enter medical claim: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Thank you for using VeriStream-X!")
                break
            
            if not user_input:
                continue
            
            result = predict_misinformation(user_input, model, tokenizer, device)
            
            emoji = "✅ REAL" if result['prediction'] == "REAL" else "❌ FAKE"
            
            print(f"\n🔍 ANALYSIS:")
            print(f"Prediction: {emoji}")
            print(f"Confidence: {result['confidence']:.1%}")
            print(f"Real Score: {result['real_score']:.4f}")
            print(f"Fake Score: {result['fake_score']:.4f}")
            print("-" * 40)
            
        except KeyboardInterrupt:
            print("\n👋 Thank you for using VeriStream-X!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            continue

def main():
    """Main function to run the test suite"""
    
    print("🚀 VeriStream-X Medical Misinformation Detector - Test Suite")
    print("=" * 80)
    
    # Run comprehensive test
    accuracy, avg_confidence = run_comprehensive_test()
    
    # Ask if user wants interactive mode
    print("\n" + "="*80)
    user_choice = input("Would you like to try interactive mode? (yes/no): ").strip().lower()
    
    if user_choice in ['yes', 'y']:
        interactive_mode()
    else:
        print("\n👋 Thank you for using VeriStream-X!")

if __name__ == "__main__":
    main()