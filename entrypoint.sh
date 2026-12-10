#!/bin/sh

echo "Applying database migrations..."
python manage.py migrate --noinput || echo "Database migrate warning (continuing)..."

SSL_ARGS=""
CERT_FILE=""
KEY_FILE=""

# Check for certificate & key files in /app/certs/ or /app/
if [ -f "/app/certs/cert.crt" ] && [ -f "/app/certs/cert.key" ]; then
    CERT_FILE="/app/certs/cert.crt"
    KEY_FILE="/app/certs/cert.key"
elif [ -f "/app/certs/vbsagent.tail9c1eb6.ts.net.crt" ] && [ -f "/app/certs/vbsagent.tail9c1eb6.ts.net.key" ]; then
    CERT_FILE="/app/certs/vbsagent.tail9c1eb6.ts.net.crt"
    KEY_FILE="/app/certs/vbsagent.tail9c1eb6.ts.net.key"
elif [ -f "/app/vbsagent.tail9c1eb6.ts.net.crt" ] && [ -f "/app/vbsagent.tail9c1eb6.ts.net.key" ]; then
    CERT_FILE="/app/vbsagent.tail9c1eb6.ts.net.crt"
    KEY_FILE="/app/vbsagent.tail9c1eb6.ts.net.key"
fi

if [ -n "$CERT_FILE" ] && [ -n "$KEY_FILE" ]; then
    echo "========================================="
    echo "Found SSL Certificates!"
    echo "Certificate: $CERT_FILE"
    echo "Private Key: $KEY_FILE"
    echo "Starting Gunicorn in HTTPS (SSL) mode..."
    echo "========================================="
    SSL_ARGS="--certfile=$CERT_FILE --keyfile=$KEY_FILE"
else
    echo "========================================="
    echo "No SSL certificates found in /app/certs/."
    echo "Starting Gunicorn in standard HTTP mode..."
    echo "========================================="
fi

echo "Starting Gunicorn server on 0.0.0.0:${PORT:-8000}..."
exec gunicorn smart_anton_project.wsgi:application \
    --name smart_anton_website \
    --bind 0.0.0.0:${PORT:-8000} \
    $SSL_ARGS \
    --workers 3 \
    --threads 2 \
    --timeout 120 \
    --log-level info \
    --access-logfile - \
    --error-logfile -
