import os
import json
from dotenv import load_dotenv
import requests
import pathlib
import time
import base64
import random
import uuid
from PIL import Image
from app.services.article_service import MODEL_CONFIG, completion

# Function to refine the paragraph prompt by adding more details
def enhance_paragraph_prompt(paragraph):
    """
    Enhance the paragraph into a more detailed image generation prompt.
    """
    enhanced_prompt = f"Create a vivid, cinematic illustration that captures the essence of this narrative context: {paragraph}. " \
                      "Use rich, symbolic imagery that represents the key themes and emotions of the text. " \
                      "Ensure the visualization is detailed, evocative, and directly relates to the paragraph's core message."
    return enhanced_prompt

def read_master_article(file_path):
    """
    Read the master article from a text file and split it into paragraphs.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Split the content into paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        return paragraphs
    except Exception as e:
        print(f"Error reading article: {str(e)}")
        return []

def retrieve_images(search_query, num_images=1, images_folder=None):
    """
    Retrieve images from Google based on the search query.
    
    Args:
        search_query: The search query for image retrieval
        num_images: Number of images to retrieve
        images_folder: UUID folder path to store images
    """
    load_dotenv()
    
    api_key = os.getenv("GOOGLE_API_KEY")
    cse_id = os.getenv("GOOGLE_CSE_ID")
    
    downloaded_image_paths = []
    
    try:
        response = requests.get(
            "https://www.googleapis.com/customsearch/v1",
            params={
                "key": api_key,
                "cx": cse_id,
                "q": search_query,
                "searchType": "image",
                "num": 1
            }
        )
        
        response.raise_for_status()
        
        data = response.json()
        if 'error' in data:
            print(f"Error {data['error']['code']}: {data['error']['message']}")
            return None
        
        items = data.get("items", [])
        if not items:
            print("No image found for the search query.")
            return None
        
        for i, item in enumerate(items):
            image_url = item["link"]
            try:
                image_response = requests.get(image_url, timeout=10)
                image_response.raise_for_status()
                
                content_type = image_response.headers.get('content-type', '')
                extension = 'jpg'
                if 'png' in content_type:
                    extension = 'png'
                elif 'gif' in content_type:
                    extension = 'gif'
                elif 'jpeg' in content_type or 'jpg' in content_type:
                    extension = 'jpg'
                
                # Create a descriptive filename based on paragraph content
                filename = str(uuid.uuid4())
                image_path = os.path.join(images_folder, f"paragraph_retrieved_{filename}.{extension}")
                with open(image_path, "wb") as f:
                    f.write(image_response.content)
                
                downloaded_image_paths.append(str(image_path))
                print(f"Downloaded {os.path.basename(image_path)}")
                
                # Display image
                img = Image.open(image_path)
                img.show()
                
            except Exception as e:
                print(f"Failed to download image from {image_url}: {str(e)}")
        
        return downloaded_image_paths
    
    except Exception as e:
        print(f"Error retrieving image: {str(e)}")
        return None

def generate_image_with_stability(prompt, images_folder=None):
    """
    Generate an image based on a prompt using Stability AI's API
    
    Args:
        prompt: The prompt for image generation
        images_folder: UUID folder path to store images
    """
    load_dotenv()

    api_key = os.getenv("STABILITY_AI_KEY")  
    
    # Updated endpoint with a correct model name
    url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # Parameters for SDXL
    body = {
        "text_prompts": [
            {
                "text": prompt,
                "weight": 1.0
            }
        ],
        "cfg_scale": 7.0,
        "height": 1024,
        "width": 1024,
        "samples": 1,
        "steps": 30,
        "style_preset": "photographic"  # Using photographic style for more realistic results
    }
    
    print(f"Generating realistic image with Stability AI...")
    
    try:
        response = requests.post(url, headers=headers, json=body)
        
        if response.status_code == 200:
            data = response.json()
            
            # Format filename based on first few words of prompt
            first_words = str(uuid.uuid4())
            image_path = os.path.join(images_folder, f"paragraph_sdxl_{first_words}.png")
            
            # Save the image
            for i, image in enumerate(data["artifacts"]):
                with open(image_path, "wb") as f:
                    f.write(base64.b64decode(image["base64"]))
                
                # Display image
                img = Image.open(image_path)
                img.show()
                
                print(f"Success! Image saved as {os.path.basename(image_path)}")
                return str(image_path)
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"Error generating image: {str(e)}")
        return None

def generate_images(master_article_text, green_mode=True):
    """
    Generate or retrieve images for paragraphs in the provided article text.
    Creates a unique UUID folder for each run.
    
    Parameters:
    master_article_text (str): The full text of the article to process
    green_mode (bool): If True, only retrieves images (lower carbon footprint)
                      If False, decides between retrieval or generation for each paragraph
                      
    Returns:
    str: The UUID folder containing all generated/retrieved images
    """
    # Create a unique images folder using UUID
    images_folder_id = str(uuid.uuid4())
    current_dir = pathlib.Path(__file__).parent
    temp_files_dir = current_dir.parent / "temp_files"
    images_folder = os.path.join(temp_files_dir, images_folder_id)
    
    # Create the folder if it doesn't exist
    os.makedirs(images_folder, exist_ok=True)
    
    print(f"Created unique image folder: {images_folder_id}")
    
    # Create paragraphs from the input text
    num_parts = 3
    part_length = len(master_article_text) // num_parts 
    paragraphs = [master_article_text[i * part_length:(i + 1) * part_length] for i in range(num_parts)]
    
    if not paragraphs:
        print("No paragraphs found in the article text.")
        return images_folder
    
    print(f"Found {len(paragraphs)} paragraphs in the article.")
    
    if green_mode:
        print("Using retrieval mode for all paragraphs (green_mode is active)")
        process_paragraphs_retrieval(paragraphs, images_folder)
    else:
        print("Using optional mode: API will decide retrieval or generation for each paragraph")
        process_paragraphs_optional(paragraphs, images_folder)
    
    print(f"\nAll images saved to folder: {images_folder_id}")
    return images_folder

def process_paragraphs_retrieval(paragraphs, images_folder):
    """
    Process all paragraphs using retrieval only
    
    Args:
        paragraphs: List of paragraphs to process
        images_folder: UUID folder path to store images
    """
    processed_images = []
    for i, paragraph in enumerate(paragraphs, 1):
        print(f"\n--- Paragraph {i} ---")
        print(paragraph[:150] + "..." if len(paragraph) > 150 else paragraph)
        
        print(f"Retrieving image for paragraph {i}...")
        image_paths = retrieve_images(paragraph[:100], 1, images_folder)  # Use first 100 chars as search query
        
        if image_paths:
            processed_images.append({
                'paragraph_number': i,
                'paragraph_text': paragraph[:150] + "..." if len(paragraph) > 150 else paragraph,
                'image_path': image_paths[0],
                'method': 'retrieved'
            })
    
    return processed_images

def process_paragraphs_optional(paragraphs, images_folder):
    """
    Process each paragraph by deciding whether to use retrieval or generation
    
    Args:
        paragraphs: List of paragraphs to process
        images_folder: UUID folder path to store images
    """
    processed_images = []
    for i, paragraph in enumerate(paragraphs, 1):
        print(f"\n--- Paragraph {i} ---")
        print(paragraph[:150] + "..." if len(paragraph) > 150 else paragraph)
        
        # Decision algorithm for whether to use retrieval or generation
        # - Use retrieval when words need to be displayed
        # - Use generation when people or landscapes are involved
        
        # Keywords for text/word-focused content
        text_keywords = ["text", "word", "label", "display", "quote", "write", "read", "letter", "font", 
                         "title", "heading", "caption", "script", "paragraph", "sign", "bulletin", "headline"]
        
        # Keywords for people and landscapes
        imagery_keywords = ["people", "person", "man", "woman", "child", "family", "crowd", "group", 
                            "landscape", "mountain", "ocean", "forest", "beach", "river", "lake", "city", 
                            "building", "street", "sky", "nature", "scene", "scenery", "view", "portrait"]
        
        # Count occurrences of text-focused words
        text_score = sum(1 for keyword in text_keywords if keyword.lower() in paragraph.lower())
        
        # Count occurrences of imagery-focused words
        imagery_score = sum(1 for keyword in imagery_keywords if keyword.lower() in paragraph.lower())
        
        # Make decision based on scores
        if imagery_score > text_score:
            print(f"API decision: Generate image for paragraph {i} (contains people or landscapes)")
            enhanced_prompt = enhance_paragraph_prompt(paragraph)
            image_path = generate_image_with_stability(enhanced_prompt, images_folder)
            
            if image_path:
                processed_images.append({
                    'paragraph_number': i,
                    'paragraph_text': paragraph[:150] + "..." if len(paragraph) > 150 else paragraph,
                    'image_path': image_path,
                    'method': 'generated (SDXL)'
                })
        else:
            print(f"API decision: Retrieve image for paragraph {i} (contains text or words to display)")
            image_paths = retrieve_images(paragraph[:100], 1, images_folder)
            
            if image_paths:
                processed_images.append({
                    'paragraph_number': i,
                    'paragraph_text': paragraph[:150] + "..." if len(paragraph) > 150 else paragraph,
                    'image_path': image_paths[0],
                    'method': 'retrieved'
                })
    
    return processed_images
