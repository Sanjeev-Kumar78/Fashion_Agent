"""
Script to list all available Gemini models from Google GenAI API
Run this to see what models you can use
"""
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Initialize client
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("Error: GOOGLE_API_KEY not found in environment")
    exit(1)

client = genai.Client(api_key=api_key)

print("=" * 80)
print("AVAILABLE GEMINI MODELS")
print("=" * 80)
print()

try:
    models = []
    for model in client.models.list():
        # Safely get description
        desc = getattr(model, 'description', None)
        if desc and isinstance(desc, str):
            desc_short = desc[:100] + '...' if len(desc) > 100 else desc
        else:
            desc_short = 'N/A'

        models.append({
            'name': model.name,
            'display_name': getattr(model, 'display_name', 'N/A'),
            'description': desc_short,
            'supported_generation_methods': getattr(model, 'supported_generation_methods', [])
        })

    if not models:
        print("No models found. Please check your API key and internet connection.")
    else:
        # Print models in categories
        print("TEXT GENERATION MODELS:")
        print("-" * 80)
        text_count = 0
        for model in models:
            if 'gemini' in model['name'].lower() and 'embedding' not in model['name'].lower():
                print(f"  • {model['name']}")
                if model['display_name'] != 'N/A':
                    print(f"    Display: {model['display_name']}")
                if model['description'] != 'N/A':
                    print(f"    Description: {model['description']}")
                if model['supported_generation_methods']:
                    print(
                        f"    Methods: {', '.join(model['supported_generation_methods'])}")
                print()
                text_count += 1

        if text_count == 0:
            print("  No text generation models found")
            print()

        print("\nEMBEDDING MODELS:")
        print("-" * 80)
        embed_count = 0
        for model in models:
            if 'embedding' in model['name'].lower():
                print(f"  • {model['name']}")
                if model['display_name'] != 'N/A':
                    print(f"    Display: {model['display_name']}")
                if model['description'] != 'N/A':
                    print(f"    Description: {model['description']}")
                if model['supported_generation_methods']:
                    print(
                        f"    Methods: {', '.join(model['supported_generation_methods'])}")
                print()
                embed_count += 1

        if embed_count == 0:
            print("  No embedding models found")
            print()

        print("\nCURRENTLY CONFIGURED MODELS:")
        print("-" * 80)
        print(
            f"  Text/Vision: {os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')}")
        print(
            f"  Embedding:   {os.getenv('GEMINI_EMBEDDING_MODEL', 'text-embedding-004')}")
        print()

        print(f"\nTotal models available: {len(models)}")

except Exception as e:
    import traceback
    print(f"Error listing models: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
finally:
    client.close()

print()
print("=" * 80)
