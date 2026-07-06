# Run job-radar anywhere with `docker run -p 7860:7860 <image>`.
# Also used to deploy the live demo on Hugging Face Spaces (Docker SDK).
FROM python:3.11-slim

# HF Spaces run as UID 1000; set up a writable home so Streamlit is happy.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH
WORKDIR $HOME/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade -r requirements.txt

COPY --chown=user . .

EXPOSE 7860
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]
