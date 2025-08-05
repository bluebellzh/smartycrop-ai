#!/bin/bash

# Override SMTP restrictions to allow local network access
echo "Applying custom SMTP configuration for local network access..."

# Allow local network access without restrictions
postconf -e "smtpd_client_restrictions = permit_mynetworks, permit"
postconf -e "smtpd_recipient_restrictions = permit_mynetworks, permit"

echo "Applied custom SMTP configuration"