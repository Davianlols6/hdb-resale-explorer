FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY hdb_dashboard.py .
COPY hdb_resale_combined.csv .

# Expose port
EXPOSE 8050

# Run with gunicorn for production
CMD ["gunicorn", "hdb_dashboard:server", "--bind", "0.0.0.0:8050", "--workers", "2"]
