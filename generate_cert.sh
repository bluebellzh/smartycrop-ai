#!/bin/bash

# Generate self-signed certificate for local HTTPS testing
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365 \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

chmod 600 key.pem
echo "Certificate generated! Use https://localhost:5000 for testing"