#light weigh Python:linux IMage
FROM python:3.12-slim

# Create Workfolder
WORKDIR /app

# copy requirements and install libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy the python files to run the code in the container
COPY summarizer.py app.py ./

# open port 8000 so web traffic can enter
EXPOSE 8000

# start fastapi server when container turns on
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

