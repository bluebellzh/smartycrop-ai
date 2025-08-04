#!/bin/bash
# Grant admin role to a user

if [ $# -eq 0 ]; then
    echo "Usage: ./grant_admin.sh <email>"
    echo "Example: ./grant_admin.sh crystalzhang@outlook.com"
    exit 1
fi

EMAIL=$1

# Run the Python script inside the api container
docker compose exec api python grant_admin_docker.py "$EMAIL"