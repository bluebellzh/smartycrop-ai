#!/usr/bin/env python3
import ssl
from app import create_app

if __name__ == '__main__':
    app = create_app()
    
    # Create SSL context
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('cert.pem', 'key.pem')
    
    print("Running with HTTPS on https://localhost:5000")
    print("Add https://localhost:5000/auth/apple/callback to Apple Developer Console")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        ssl_context=context,
        debug=True
    )