# Use a lightweight Python base image
FROM python:3.12-slim

# Set environment variables to ensure Python behaves predictably
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set working directory
WORKDIR /app

# Copy dependency file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install additional tools (if necessary)
RUN apt-get update && apt-get install -y \
    curl \
    postgresql-15-pgrouting \
    && apt-get clean
# Copy the application code
COPY . .

# Set Flask environment variables
ENV FLASK_APP=run.py
ENV FLASK_ENV=development

# Expose Flask's default port
EXPOSE 5000

# Command to run the Flask app
CMD ["flask", "run", "--host=0.0.0.0"]
