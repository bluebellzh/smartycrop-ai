#!/bin/bash

# Generate self-signed certificate for local HTTPS development
mkdir -p certs

# Generate private key
openssl genrsa -out certs/localhost.key 2048

# Generate certificate signing request
openssl req -new -key certs/localhost.key -out certs/localhost.csr -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# Generate self-signed certificate
openssl x509 -req -days 365 -in certs/localhost.csr -signkey certs/localhost.key -out certs/localhost.crt

# Clean up CSR
rm certs/localhost.csr

echo "Certificates generated in ./certs/"
echo "- certs/localhost.key (private key)"
echo "- certs/localhost.crt (certificate)"