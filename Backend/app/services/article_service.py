from litellm import completion
import os
from dotenv import load_dotenv
from fpdf import FPDF
import uuid
import datetime
import re
import unicodedata


MODEL_CONFIG = {
    "openai/gpt-4o-mini": {
        "api_key_env": "OPENAI_API_KEY",
        "provider": "openai"
    },
    "openai/gpt-3.5-turbo": {
        "api_key_env": "OPENAI_API_KEY",
        "provider": "openai"
    },
    "deepseek/deepseek-chat": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "provider": "deepseek"
    },
    "gemini/gemini-2.0-flash": { 
        "api_key_env": "GEMINI_API_KEY",
        "provider": "gemini"
    }
}

def generate_main_article_with_web_data(topic: str, model: str, rag_data = None, max_tokens: int = 1000):
    """
    Access latest news, and use it to generate an article about the prompt
    
    Parameters:
      topic (str): The prompt to use.
      model (str): The model to use.
      max_tokens: Optional int; if None, defaults to 1000.
    Returns:
      title, text - a tuple of strings, the title of the article and it's text.
    Raises:
      ValueError: If the model is not from the supported list.
      ValueError: If the OpenAI API key is not present.
      Exception: If the returned text had too many or too few special delimiter characters ||
    """
    
    load_dotenv()

    if model not in MODEL_CONFIG:
        raise ValueError(f"Unsupported model: {model}. Choose from {list(MODEL_CONFIG.keys())}")

    api_key_env = MODEL_CONFIG[model]["api_key_env"]
    provider = MODEL_CONFIG[model]["provider"]
    api_key = os.getenv(api_key_env)

    if not api_key:
        raise ValueError(f"API key for {model} is missing. Set {api_key_env} in environment variables.")

    response = completion(
        model=model,
        messages=[
            {"role": "system", "content": "You are an expert article writer. Your goal is to write a knowledge base answering the user prompt, which will be then be transformed into other styles of article and podcast scripts. Thus the article must be objective and factual, quoting from sources if provided. Do not put any special formatting characters, just return raw text. Do not even put newline characters (backslash n). You must begin the script with a 4 word max descriptive title for the script, followed by the characters || as a delimiter, with no spaces. For instance, if someone asks: What are some practices for greener computing, your response might begin as: Green Computing Practices||Beginning of the article..."},
            {"role": "user", "content": f"Write a detailed article about {topic} using these relevant quotes:{str(rag_data)}" }
        ],
        max_tokens=max_tokens,
        api_key=api_key,
        custom_llm_provider=provider 
    )
  
    result : str = response['choices'][0]['message']['content']
    rs = result.split("||")
    if len(rs) != 2: 
        raise Exception("Delimiter found multiple times.")
    title = rs[0]
    article_text = rs[1].replace('\n', ' ')
    
    return title, article_text

def master_text_to_newspaper_article(master_text: str, model: str, image_dir: str):
    """
    Convert master text into a newspaper article using the specified LLM provider.
    
    Parameters:
        master_text (str): The text to convert into a newspaper article
        model (str) : the model to use
    
    Returns:
        str: The path to the generated PDF
    """
    
    load_dotenv()
        
    if model not in MODEL_CONFIG:
        raise ValueError(f"Unsupported model: {model}. Choose from {list(MODEL_CONFIG.keys())}")
    
    api_key_env = MODEL_CONFIG[model]["api_key_env"]
    provider = MODEL_CONFIG[model]["provider"]
    api_key = os.getenv(api_key_env)
    
    if not api_key:
        raise ValueError(f"API key for {model} is missing. Set {api_key_env} in environment variables.")
    
    newspaper_content_response = completion(
        model=model,
        messages=[
            {"role": "system", "content": """You are an expert newspaper journalist. Rewrite the provided text in a formal, 
            newspaper-like tone with the following characteristics:
            - Write in third person perspective
            - Use formal, objective language
            - Include relevant facts and figures
            - Avoid editorializing or opinion statements
            - Use proper attribution for any claims or statements
            - Maintain a professional, authoritative tone throughout
            - Do NOT use bullet points, headings, or subtitles
            - Format as continuous paragraphs of text only
            - Do not include section titles or any form of text formatting
            - Only use ASCII characters
            
            Preserve all the key information from the original text, but restructure and rewrite it to match the style of a high-quality newspaper article. Do not add fictional quotes or made-up statistics."""},
            {"role": "user", "content": master_text}
        ],
        max_tokens=1500,
        api_key=api_key,
        custom_llm_provider=provider
    )
    
    try:
        newspaper_content = newspaper_content_response.choices[0].message.content.strip()
    except (AttributeError, TypeError):
        newspaper_content = newspaper_content_response['choices'][0]['message']['content'].strip()
    
    newspaper_content = unicodedata.normalize('NFKD', newspaper_content).encode('ascii', 'ignore').decode('ascii')
    
    title_response = completion(
        model=model,
        messages=[
            {"role": "system", "content": "You are an expert newspaper headline writer. Create a compelling, concise title for the following article. Keep it under 60 characters. Make it catchy and informative. Do not use any special formatting or newlines."},
            {"role": "user", "content": newspaper_content}
        ],
        max_tokens=50,
        api_key=api_key,
        custom_llm_provider=provider
    )
    
    try:
        title = title_response.choices[0].message.content.strip()
    except (AttributeError, TypeError):
        title = title_response['choices'][0]['message']['content'].strip()
    
    title = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode('ascii')
    
    summary_response = completion(
        model=model,
        messages=[
            {"role": "system", "content": "You are an expert at summarizing text. Create a concise 1-2 sentence summary of the following article. Keep it under 150 characters. Do not use any special formatting or newlines."},
            {"role": "user", "content": newspaper_content}
        ],
        max_tokens=100,
        api_key=api_key,
        custom_llm_provider=provider
    )
    
    try:
        summary = summary_response.choices[0].message.content.strip()
    except (AttributeError, TypeError):
        summary = summary_response['choices'][0]['message']['content'].strip()
    
    summary = unicodedata.normalize('NFKD', summary).encode('ascii', 'ignore').decode('ascii')
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', size=32)
    pdf.cell(0, 20, "PARTICLE NEWS", 0, 1, 'C')
    pdf.ln(2)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    start_y = pdf.get_y()
    temp_pdf = FPDF()
    temp_pdf.add_page()
    temp_pdf.set_font('Helvetica', 'B', size=24)
    title_lines = temp_pdf.multi_cell(120, 8, title, 0, 'L', split_only=True)
    title_height = len(title_lines) * 8
    temp_pdf.set_font('Helvetica', 'I', size=12)
    summary_lines = temp_pdf.multi_cell(120, 6, summary, 0, 'L', split_only=True)
    summary_height = len(summary_lines) * 6
    
    pub_info_height = 8
    total_text_height = title_height + 2 + summary_height + 2 + pub_info_height
    
    image_height = max(total_text_height, 40)
    image_width = image_height
    image_x = pdf.w - 10 - image_width
    
    pdf.set_font('Helvetica', 'B', size=24)
    pdf.set_x(10)
    pdf.multi_cell(image_x - 15, 8, title, 0, 'L')
    pdf.ln(2)
    pdf.set_font('Helvetica', 'I', size=12)
    pdf.set_x(10)
    pdf.multi_cell(image_x - 15, 6, summary, 0, 'L')
    pdf.ln(2)
    
    current_date = datetime.datetime.now().strftime("%B %d, %Y")
    pdf.set_font('Helvetica', 'I', size=10)
    pdf.set_x(10)
    pdf.cell(image_x - 15, 8, f"Published: {current_date} | Generated by {model}", 0, 1, 'L')
    
    # Find the first image in the temp_files directory
    image_files = []
    for file in os.listdir(image_dir):
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            image_files.append(os.path.join(image_dir, file))
    
    image_files.sort()
    
    # Add the first image if available, otherwise use placeholder
    if image_files:
        try:
            pdf.image(image_files[0], x=image_x, y=start_y, w=image_width, h=image_height)
        except Exception as e:
            # Fallback to placeholder if image loading fails
            pdf.set_draw_color(0, 0, 0)
            pdf.set_line_width(0.5)
            pdf.rect(image_x, start_y, image_width, image_height)
            pdf.line(image_x, start_y, image_x + image_width, start_y + image_height)
            pdf.line(image_x + image_width, start_y, image_x, start_y + image_height)
            pdf.set_font('Helvetica', '', size=8)
            pdf.set_xy(image_x, start_y + image_height/2 - 4)
            pdf.cell(image_width, 8, "Image Placeholder", 0, 1, 'C')
    else:
        # Use placeholder if no images available
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(0.5)
        pdf.rect(image_x, start_y, image_width, image_height)
        pdf.line(image_x, start_y, image_x + image_width, start_y + image_height)
        pdf.line(image_x + image_width, start_y, image_x, start_y + image_height)
        pdf.set_font('Helvetica', '', size=8)
        pdf.set_xy(image_x, start_y + image_height/2 - 4)
        pdf.cell(image_width, 8, "Image Placeholder", 0, 1, 'C')
    
    text_bottom = pdf.get_y()
    image_bottom = start_y + image_height
    pdf.set_y(max(text_bottom, image_bottom) + 5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    hasTextRemaining = False
    
    # Store the position after the header line
    after_header_y = pdf.get_y()
    after_header_x = pdf.get_x()
    
    # Calculate equal column widths (total width 190, divided by 3, with 10px margins between)
    column_width = (190 - 20) / 3  # 190 is total width (200-10), subtract 20 for two 10px margins between columns
    
    # Store the position of the second image placeholder
    second_image_x_start = image_x
    second_image_x_end = image_x + image_width
    second_image_y_start = after_header_y
    second_image_y_end = after_header_y + image_height

    # Update column definitions to account for the image
    # Third column starts at the top (after header)
    # First and second columns start below the image
    first_column_x_start = 10
    first_column_x_end = first_column_x_start + column_width
    first_column_y_start = second_image_y_end + 15  # Start below the image + caption with some margin
    first_column_y_end = 277  # Fixed height to bottom of page

    second_column_x_start = first_column_x_end + 10  # 10px margin
    second_column_x_end = second_column_x_start + column_width
    second_column_y_start = first_column_y_start  # Same as first column
    second_column_y_end = first_column_y_end

    third_column_x_start = second_column_x_end + 10  # 10px margin
    third_column_x_end = 200  # Align with header line end
    third_column_y_start = after_header_y  # Starts at the top (next to image)
    third_column_y_end = first_column_y_end

    # Add second image in content area
    content_image_x = 10
    content_image_width = second_column_x_end - content_image_x - 10  # Width spans almost to second column end
    content_image_height = 60  # Keep original height
    
    # Create image placeholder or add second image if available
    if len(image_files) >= 2:
        try:
            # Use the second image from the directory
            pdf.image(image_files[1], x=content_image_x, y=after_header_y, w=content_image_width, h=content_image_height)
            
            # Add a caption for the image
            pdf.set_font('Helvetica', 'I', size=8)
            pdf.set_xy(content_image_x, after_header_y + content_image_height + 2)
            pdf.cell(content_image_width, 8, "Image related to article", 0, 1, 'C')
        except Exception as e:
            # Fallback to placeholder if image loading fails
            pdf.set_draw_color(0, 0, 0)
            pdf.set_line_width(0.5)
            pdf.rect(content_image_x, after_header_y, content_image_width, content_image_height)
            pdf.line(content_image_x, after_header_y, content_image_x + content_image_width, after_header_y + content_image_height)
            pdf.line(content_image_x + content_image_width, after_header_y, content_image_x, after_header_y + content_image_height)
            pdf.set_font('Helvetica', '', size=8)
            pdf.set_xy(content_image_x, after_header_y + content_image_height/2 - 4)
            pdf.cell(content_image_width, 8, "Image Placeholder", 0, 1, 'C')
            
            # Add description placeholder below the image
            pdf.set_font('Helvetica', 'I', size=8)
            pdf.set_xy(content_image_x, after_header_y + content_image_height + 2)
            pdf.cell(content_image_width, 8, "Image Description Placeholder", 0, 1, 'C')
    else:
        # Use placeholder if no second image is available
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(0.5)
        pdf.rect(content_image_x, after_header_y, content_image_width, content_image_height)
        pdf.line(content_image_x, after_header_y, content_image_x + content_image_width, after_header_y + content_image_height)
        pdf.line(content_image_x + content_image_width, after_header_y, content_image_x, after_header_y + content_image_height)
        pdf.set_font('Helvetica', '', size=8)
        pdf.set_xy(content_image_x, after_header_y + content_image_height/2 - 4)
        pdf.cell(content_image_width, 8, "Image Placeholder", 0, 1, 'C')
        
        # Add description placeholder below the image
        pdf.set_font('Helvetica', 'I', size=8)
        pdf.set_xy(content_image_x, after_header_y + content_image_height + 2)
        pdf.cell(content_image_width, 8, "Image Description Placeholder", 0, 1, 'C')

    # Store the position of the second image
    second_image_x_start = content_image_x
    second_image_x_end = content_image_x + content_image_width
    second_image_y_start = after_header_y
    second_image_y_end = after_header_y + content_image_height

    # Define column positions and widths
    columns = [
        (third_column_x_start, third_column_x_end, third_column_y_start, third_column_y_end),  # Third column first (top right)
        (first_column_x_start, first_column_x_end, first_column_y_start, first_column_y_end),  # First column second (bottom left)
        (second_column_x_start, second_column_x_end, second_column_y_start, second_column_y_end)  # Second column last (bottom middle)
    ]
    
    # Optional subtle column dividers - only use in final version if desired
    # pdf.set_draw_color(200, 200, 200)  # Light gray
    # pdf.set_line_width(0.1)
    # pdf.line(first_column_x_end + 5, first_column_y_start, first_column_x_end + 5, first_column_y_end)
    # pdf.line(second_column_x_end + 5, first_column_y_start, second_column_x_end + 5, first_column_y_end)
    # pdf.line(third_column_x_start - 5, third_column_y_start, third_column_x_start - 5, third_column_y_end)

    # Debug markers - Remove in production
    # pdf.set_draw_color(0, 0, 0) 
    # pdf.set_line_width(0.5)
    
    # # Second image placeholder coordinates
    # pdf.circle(second_image_x_start, second_image_y_start, 1)
    # pdf.circle(second_column_x_end, second_image_y_start, 1)
    # pdf.circle(second_image_x_start, second_image_y_end, 1)
    # pdf.circle(second_column_x_end, second_image_y_end, 1)
    
    # # First column coordinates
    # pdf.circle(first_column_x_start, first_column_y_start, 1)
    # pdf.circle(first_column_x_end, first_column_y_start, 1)
    # pdf.circle(first_column_x_start, first_column_y_end, 1)
    # pdf.circle(first_column_x_end, first_column_y_end, 1)
    
    # # Second column coordinates
    # pdf.circle(second_column_x_start, second_column_y_start, 1)
    # pdf.circle(second_column_x_end, second_column_y_start, 1)
    # pdf.circle(second_column_x_start, second_column_y_end, 1)
    # pdf.circle(second_column_x_end, second_column_y_end, 1)
    
    # # Third column coordinates
    # pdf.circle(third_column_x_start, third_column_y_start, 1)
    # pdf.circle(third_column_x_end, third_column_y_start, 1)
    # pdf.circle(third_column_x_start, third_column_y_end, 1)
    # pdf.circle(third_column_x_end, third_column_y_end, 1)

    # Add newspaper content to the columns
    pdf.set_font('Times', '', size=10)
    pdf.set_text_color(0, 0, 0)
    
    # Format the newspaper content
    if newspaper_content:
        current_column = 0  # Start with the third column (index 0 after reordering)
        current_x = columns[current_column][0] + 2  # Add small margin
        current_y = columns[current_column][2] + 2  # Add small margin
        
        # Split content into paragraphs, ensuring clean splits
        paragraphs = [p.strip() for p in re.split(r'\n\s*\n', newspaper_content) if p.strip()]
        hasTextRemaining = False
        remaining_text = ""
        
        for paragraph in paragraphs:
            # Clean up any extra whitespace
            paragraph = ' '.join(paragraph.split())
            
            # If we have remaining text from previous split, prepend it
            if remaining_text:
                paragraph = remaining_text + " " + paragraph
                remaining_text = ""
            
            while paragraph:  # Continue until paragraph is fully printed
                if current_column >= len(columns):
                    hasTextRemaining = True
                    remaining_text = paragraph
                    break
                
                # Set position for this paragraph
                pdf.set_xy(current_x, current_y)
                
                # Calculate available height in current column
                available_height = columns[current_column][3] - current_y - 2
                column_width = columns[current_column][1] - columns[current_column][0] - 4
                
                # Get as much text as will fit in the available height
                pdf.set_font('Times', '', size=10)
                lines = pdf.multi_cell(column_width, 5, paragraph, 0, 'J', False, split_only=True)
                lines_that_fit = int(available_height / 5)  # 5 is the line height
                
                if lines_that_fit <= 0:  # No space in current column
                    current_column += 1
                    if current_column >= len(columns):
                        hasTextRemaining = True
                        remaining_text = paragraph
                        break
                    current_x = columns[current_column][0] + 2
                    current_y = columns[current_column][2] + 2
                    continue
                
                # Get text that fits and remaining text
                text_that_fits = '\n'.join(lines[:lines_that_fit])
                remaining_lines = lines[lines_that_fit:]
                
                # Print the text that fits
                pdf.set_xy(current_x, current_y)
                actual_height = pdf.multi_cell(column_width, 5, text_that_fits, 0, 'J')
                current_y = pdf.get_y() + 3
                
                # If we have remaining lines, prepare them for next column
                if remaining_lines:
                    paragraph = ' '.join(remaining_lines)
                    current_column += 1
                    if current_column >= len(columns):
                        hasTextRemaining = True
                        remaining_text = paragraph
                        break
                    current_x = columns[current_column][0] + 2
                    current_y = columns[current_column][2] + 2
                else:
                    paragraph = ""  # Paragraph is complete
            
            if hasTextRemaining:
                break

    page_height = 297  # A4 height in mm
    margin_top = 10
    margin_bottom = 10
    usable_height = page_height - margin_top - margin_bottom
    
    if hasTextRemaining:
        # Continue writing remaining text across additional pages
        page_num = 1  # Track which additional page we're on
        
        while remaining_text:
            # Add new page
            pdf.add_page()
            page_num += 1
            
            # Add a small header for additional pages
            pdf.set_font('Helvetica', 'B', size=14)
            pdf.cell(0, 10, f"PARTICLE NEWS - Page {page_num}", 0, 1, 'C')
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(5)
            
            # Calculate y-coordinates for this page
            page_y_start = pdf.get_y()
            page_y_end = 277  # A4 height minus margins
            
            # For continuation pages, create three equal columns
            continuation_column_width = (190) / 3  # 190 is page width minus margins
            
            # Reset column positions for new page with equal heights and widths
            columns = [
                (10, 10 + continuation_column_width, page_y_start, page_y_end),
                (20 + continuation_column_width, 20 + 2*continuation_column_width, page_y_start, page_y_end),
                (30 + 2*continuation_column_width, 200, page_y_start, page_y_end)
            ]
            
            # Reset column counter and position
            current_column = 0
            current_x = columns[current_column][0] + 2
            current_y = columns[current_column][2] + 2
            
            # Process remaining text through columns
            processed_all_text = False
            
            while not processed_all_text and current_column < len(columns):
                # Calculate available height in current column
                available_height = columns[current_column][3] - current_y - 2
                column_width = columns[current_column][1] - columns[current_column][0] - 4
                
                # Split remaining text into paragraphs for better flow
                paragraphs = [p.strip() for p in re.split(r'\n\s*\n', remaining_text) if p.strip()]
                if not paragraphs:
                    paragraphs = [remaining_text]
                
                # Reset the remaining text as we'll rebuild it if needed
                remaining_text = ""
                
                for paragraph in paragraphs:
                    # Clean up any extra whitespace
                    paragraph = ' '.join(paragraph.split())
                    
                    # Get as much text as will fit
                    pdf.set_font('Times', '', size=10)
                    lines = pdf.multi_cell(column_width, 5, paragraph, 0, 'J', False, split_only=True)
                    lines_that_fit = int(available_height / 5)
                    
                    if lines_that_fit <= 0:  # No space in current column
                        current_column += 1
                        if current_column >= len(columns):
                            # We've run out of space on this page
                            remaining_text += " " + paragraph
                            break
                        current_x = columns[current_column][0] + 2
                        current_y = columns[current_column][2] + 2
                        available_height = columns[current_column][3] - current_y - 2
                        continue
                    
                    # Get text that fits and remaining text
                    text_that_fits = '\n'.join(lines[:lines_that_fit])
                    remaining_lines = lines[lines_that_fit:]
                    
                    # Print the text that fits
                    pdf.set_xy(current_x, current_y)
                    actual_height = pdf.multi_cell(column_width, 5, text_that_fits, 0, 'J')
                    current_y = pdf.get_y() + 3
                    available_height = columns[current_column][3] - current_y - 2
                    
                    # Update remaining text
                    if remaining_lines:
                        if current_y + 5 >= columns[current_column][3] or len(remaining_lines) * 5 > available_height:
                            # Not enough space in current column, move to next
                            remaining_text += " " + ' '.join(remaining_lines)
                            current_column += 1
                            if current_column >= len(columns):
                                # We've run out of space on this page
                                break
                            current_x = columns[current_column][0] + 2
                            current_y = columns[current_column][2] + 2
                            available_height = columns[current_column][3] - current_y - 2
                        else:
                            # We can fit more text in this column
                            next_text = ' '.join(remaining_lines)
                            next_lines = pdf.multi_cell(column_width, 5, next_text, 0, 'J', False, split_only=True)
                            if len(next_lines) * 5 <= available_height:
                                pdf.set_xy(current_x, current_y)
                                pdf.multi_cell(column_width, 5, next_text, 0, 'J')
                                current_y = pdf.get_y() + 3
                                available_height = columns[current_column][3] - current_y - 2
                            else:
                                remaining_text += " " + next_text
                                current_column += 1
                                if current_column >= len(columns):
                                    # We've run out of space on this page
                                    break
                                current_x = columns[current_column][0] + 2
                                current_y = columns[current_column][2] + 2
                                available_height = columns[current_column][3] - current_y - 2
                
                if not remaining_text:
                    processed_all_text = True
                    break
                
                if current_column >= len(columns):
                    # We need another page
                    break
                
            # If we've processed all text, break out of the outer loop
            if processed_all_text:
                break
                
            # Visual markers for columns on continuation pages (optional)
            # pdf.set_draw_color(200, 200, 200)  # Light gray
            # pdf.set_line_width(0.1)
            
            # Draw light column separators
            # for col_idx in range(1, len(columns)):
            #     x_pos = columns[col_idx][0] - 5  # 5px margin for the separator
            #     pdf.line(x_pos, page_y_start, x_pos, page_y_end)

    f_name = str(uuid.uuid4()) + ".pdf"
    pdf_path = f"app/temp_files/{f_name}"
    pdf.output(pdf_path)
    
    return f_name

def master_text_to_twitter_thread(master_text: str, model: str, image_dir: str):
    """
    Convert master text into a Twitter thread using the specified LLM provider.
    
    Parameters:
        master_text (str): The text to convert into a Twitter thread
        llm_provider_index (int): Index to select the LLM provider:
            0 - OpenAI (default)
            1 - Deepseek
            2 - Gemini
    
    Returns:
        str: The filename of the generated PDF
    """
    
    load_dotenv()
    
    if model not in MODEL_CONFIG:
        raise ValueError(f"Unsupported model: {model}. Choose from {list(MODEL_CONFIG.keys())}")
    
    api_key_env = MODEL_CONFIG[model]["api_key_env"]
    provider = MODEL_CONFIG[model]["provider"]
    api_key = os.getenv(api_key_env)
    
    if not api_key:
        raise ValueError(f"API key for {model} is missing. Set {api_key_env} in environment variables.")
    
    twitter_response = completion(
        model=model,
        messages=[
            {"role": "system", "content": """Convert formal text into an engaging Twitter thread with:
            - Casual, conversational language
            - Internet slang (LOL, TBH, IMO, etc.)
            - Emphasis with capitalization
            - Simple, digestible points
            - Short paragraphs (each paragraph will be a separate tweet)
            - Rhetorical questions
            
            IMPORTANT FORMATTING RULES:
            - Each paragraph should be a complete thought that fits in a tweet (under 280 characters)
            - Don't add tweet numbers or "Thread:" prefixes
            - Don't split paragraphs across tweets
            - Make sure each paragraph flows naturally as its own tweet
            
            Use ASCII characters only. No Unicode, emojis, or emoticons."""},
            {"role": "user", "content": master_text}
        ],
        max_tokens=1500,
        api_key=api_key,
        custom_llm_provider=provider
    )

    try:
        twitter_text = twitter_response.choices[0].message.content
    except (AttributeError, TypeError):
        twitter_text = twitter_response['choices'][0]['message']['content']
    
    twitter_text = unicodedata.normalize('NFKD', twitter_text).encode('ascii', 'ignore').decode('ascii')
    
    paragraphs = re.split(r'\n\s*\n', twitter_text)
    
    if len(paragraphs) == 1:
        paragraphs = [p.strip() for p in twitter_text.split('\n') if p.strip()]
    
    tweets = []
    for paragraph in paragraphs:
        if not paragraph.strip():
            continue
            
        paragraph = re.sub(r'^\d+/\d+\s*', '', paragraph.strip())
        
        if len(paragraph) <= 280:
            tweets.append(paragraph)
        else:
            sentences = re.split(r'(?<=[.!?])\s+', paragraph)
            current_tweet = ""
            
            for sentence in sentences:
                if len(current_tweet + sentence) <= 280:
                    current_tweet += sentence + " "
                else:
                    if current_tweet:
                        tweets.append(current_tweet.strip())
                    current_tweet = sentence + " "
            
            if current_tweet:
                tweets.append(current_tweet.strip())
    
    image_files = []

    for file in os.listdir(image_dir):
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            image_files.append(os.path.join(image_dir, file))
    
    image_files.sort()
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', size=12)

    current_image_index = 0
    
    used_images = set()
    
    if tweets:
        # Calculate how often to insert images
        num_tweets = len(tweets)
        num_images = len(image_files)
        if num_images > 0:
            tweet_interval = max(1, num_tweets // num_images)
        
        for i, tweet in enumerate(tweets):
            # First tweet doesn't need x offset
            if i == 0:
                pdf.multi_cell(0, 10, tweet)
            else:
                pdf.set_x(35)
                pdf.multi_cell(0, 10, tweet)
            pdf.ln(5)
            
            # Add image if we're at the right interval and have images left
            if num_images > 0 and i % tweet_interval == 0 and current_image_index < len(image_files):
                try:
                    img_path = image_files[current_image_index]
                    # Calculate image dimensions to fit within page width
                    img_width = 160  # Max width
                    img_height = 90   # Max height
                    pdf.image(img_path, x=35, y=pdf.get_y(), w=img_width, h=img_height)
                    pdf.ln(img_height + 10)  # Add space after image
                    used_images.add(current_image_index)
                    current_image_index += 1
                except Exception as e:
                    print(f"Error adding image: {e}")
                    pdf.ln(5)
    
    f_name = str(uuid.uuid4()) + ".pdf"
    pdf_path = f"app/temp_files/{f_name}"
    pdf.output(pdf_path)
    
    return f_name