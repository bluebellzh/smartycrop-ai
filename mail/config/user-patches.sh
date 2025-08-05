#!/bin/bash

# Fix docker and vmail users and groups
echo "Creating docker and vmail users and groups..."
if ! getent group docker > /dev/null 2>&1; then
    groupadd -g 5000 docker
fi
if ! getent passwd docker > /dev/null 2>&1; then
    useradd -u 5000 -g docker -s /bin/bash -d /home/docker -m docker
fi

if ! getent group vmail > /dev/null 2>&1; then
    groupadd -g 5001 vmail
fi
if ! getent passwd vmail > /dev/null 2>&1; then
    useradd -u 5001 -g vmail -s /usr/sbin/nologin -d /var/mail vmail
fi

# Create mail directories with proper permissions
mkdir -p /var/mail
chown -R vmail:vmail /var/mail
chmod -R 755 /var/mail

# Fix Dovecot SSL configuration
echo "Fixing Dovecot SSL configuration..."
cat > /etc/dovecot/conf.d/10-ssl.conf << 'EOF'
# SSL/TLS support: yes, no, required. <doc/wiki/SSL.txt>
ssl = yes

# SSL protocols to use
ssl_min_protocol = TLSv1.2

# SSL ciphers to use
ssl_cipher_list = ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!SHA1
ssl_prefer_server_ciphers = yes

# SSL certificate and key paths
ssl_cert = </etc/ssl/certs/ssl-cert-snakeoil.pem
ssl_key = </etc/ssl/private/ssl-cert-snakeoil.key

# DH parameters
ssl_dh = </etc/dovecot/dh.pem
EOF

# Generate DH parameters if they don't exist
if [ ! -f /etc/dovecot/dh.pem ]; then
    echo "Generating DH parameters..."
    openssl dhparam -out /etc/dovecot/dh.pem 2048
fi

# Fix Postfix STARTTLS configuration
echo "Configuring Postfix for STARTTLS..."
postconf -e "smtpd_use_tls = yes"
postconf -e "smtpd_tls_security_level = may"
postconf -e "smtpd_tls_cert_file = /etc/ssl/certs/ssl-cert-snakeoil.pem"
postconf -e "smtpd_tls_key_file = /etc/ssl/private/ssl-cert-snakeoil.key"
postconf -e "smtpd_tls_protocols = TLSv1.2, TLSv1.3"
postconf -e "smtpd_tls_ciphers = high"
postconf -e "smtpd_tls_exclude_ciphers = aNULL, eNULL, EXPORT, DES, RC4, MD5, PSK, SRP, CAMELLIA, SEED"

# SMTP Client TLS
postconf -e "smtp_use_tls = yes"
postconf -e "smtp_tls_security_level = may"
postconf -e "smtp_tls_protocols = TLSv1.2, TLSv1.3"

# Auth configuration
postconf -e "smtpd_sasl_auth_enable = yes"
postconf -e "smtpd_sasl_type = dovecot"
postconf -e "smtpd_sasl_path = private/auth"
postconf -e "broken_sasl_auth_clients = yes"

# Fix Dovecot auth socket configuration
echo "Fixing Dovecot auth socket..."
# Copy our custom master configuration with proper auth socket
if [ -f /tmp/docker-mailserver/dovecot/10-master.conf ]; then
    cp /tmp/docker-mailserver/dovecot/10-master.conf /etc/dovecot/conf.d/10-master.conf
    echo "Applied custom Dovecot master configuration"
fi

# Ensure Dovecot can create the auth socket
mkdir -p /var/spool/postfix/private
chown postfix:postfix /var/spool/postfix/private
chmod 750 /var/spool/postfix/private

# Submission port configuration
postconf -M submission/inet="submission   inet   n   -   n   -   -   smtpd"
postconf -P "submission/inet/syslog_name=postfix/submission"
postconf -P "submission/inet/smtpd_tls_security_level=encrypt"
postconf -P "submission/inet/smtpd_sasl_auth_enable=yes"
postconf -P "submission/inet/smtpd_client_restrictions=permit_sasl_authenticated,reject"
postconf -P "submission/inet/smtpd_recipient_restrictions=permit_sasl_authenticated,reject_unauth_destination"

# Allow local network access
postconf -e "smtpd_client_restrictions = permit_mynetworks, permit_sasl_authenticated, reject_unauth_destination"
postconf -e "smtpd_recipient_restrictions = permit_mynetworks, permit_sasl_authenticated, reject_unauth_destination"
postconf -e "mynetworks = 127.0.0.0/8, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16"

echo "Email server configuration applied successfully"