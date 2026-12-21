import csv
import os
from google import genai
from google.genai import types

def generate_images(csv_path, city):
    # Initialize the GenAI client for Gemini platform on the global endpoint
    # It will automatically detect your active project and credentials
    client = genai.Client(enterprise=True, location="global")
    
    with open(csv_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            id = row['id']
            name = row['name']
            description = row['description']
            
            prompt = f"A photo of a restaurant named '{name}' in {city.capitalize()}. {description}"
            
            output_path = f"frontend/public/images/{city}/{city}_{id}.jpg"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            if os.path.exists(output_path):
                print(f"Image already exists for {name}, skipping.")
                continue
                
            print(f"Generating image for {name}...")
            try:
                result = client.models.generate_content(
                    model='gemini-nano-banana-3',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        image_config=types.ImageConfig(
                            aspect_ratio="4:3",
                            image_output_options=types.ImageConfigImageOutputOptions(
                                mime_type="image/jpeg"
                            ),
                        ),
                    ),
                )

                for part in result.candidates[0].content.parts:
                    if part.inline_data is not None and not part.thought:
                        with open(output_path, 'wb') as f:
                            f.write(part.inline_data.data)
                        break
                print(f"Saved to {output_path}")
            except Exception as e:
                print(f"Failed to generate image for {name}: {e}")

if __name__ == "__main__":
    cities = ["berlin"]
    
    for city in cities:
        csv_path = f'database/seed_data_{city}.csv'
        if os.path.exists(csv_path):
            print(f"Processing images for {city.capitalize()}...")
            generate_images(csv_path, city)
        else:
            print(f"CSV file not found: {csv_path}")
