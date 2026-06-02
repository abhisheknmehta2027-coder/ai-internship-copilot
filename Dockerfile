FROM python:3.10-slim

WORKDIR /code

# Requirements copy karke dependencies install karein
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Baaki saara project code copy karein
COPY . .

# Hugging Face Spaces strictly port 7860 demand karta hai
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]