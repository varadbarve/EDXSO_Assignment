FROM mcr.microsoft.com/playwright/python:v1.49.0-noble
RUN pip install --no-cache-dir playwright==1.49.0 prometheus-client==0.21.1
COPY probe.py /probe.py
USER pwuser
CMD ["python", "-u", "/probe.py"]
