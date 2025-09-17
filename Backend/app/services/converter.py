from pathlib import Path
import textract

def extractText(file_path):
    #supports .doc, .csv, .msg, .gif (ocr), .jpg, .mp3 (speech to text), .pdf, .png, .pptx, .txt, .wav, .xlsx
    resultString = textract.process(file_path).decode("utf-8")
    return resultString