# Use an official Python runtime as the base image
FROM python:3.11-slim

# Set environment variables to ensure output is logged immediately
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc ffmpeg && \
    rm -rf /var/lib/apt/lists/*


COPY requirements.txt .

RUN pip install --upgrade pip 
RUN pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
RUN pip install -r requirements.txt

# Copy the entire project into the container
COPY . .

EXPOSE 5000

ENV FLASK_APP=app
ENV FLASK_ENV=production  

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "wsgi:app"]