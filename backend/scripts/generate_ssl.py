"""
Generate self-signed SSL certificates for local HTTPS development.
This creates certificates valid for localhost development only.
"""
import os
import subprocess
import sys


def generate_ssl_certificates():
    """Generate self-signed SSL certificates for localhost."""
    
    cert_dir = "ssl"
    cert_file = os.path.join(cert_dir, "cert.pem")
    key_file = os.path.join(cert_dir, "key.pem")
    
    # Create ssl directory if it doesn't exist
    if not os.path.exists(cert_dir):
        os.makedirs(cert_dir)
        print(f"✓ Created {cert_dir}/ directory")
    
    # Check if certificates already exist
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print("⚠ SSL certificates already exist!")
        overwrite = input("Do you want to regenerate them? (y/N): ")
        if overwrite.lower() != 'y':
            print("Keeping existing certificates.")
            return
    
    print("\n" + "="*70)
    print("   Generating Self-Signed SSL Certificates for HTTPS")
    print("="*70 + "\n")
    
    # OpenSSL command to generate self-signed certificate
    openssl_cmd = [
        "openssl", "req", "-x509",
        "-newkey", "rsa:4096",
        "-keyout", key_file,
        "-out", cert_file,
        "-days", "365",
        "-nodes",
        "-subj", "/C=US/ST=State/L=City/O=Organization/CN=localhost"
    ]
    
    try:
        # Try to generate certificate with OpenSSL
        subprocess.run(openssl_cmd, check=True, capture_output=True)
        
        print("✓ SSL certificates generated successfully!")
        print(f"  - Certificate: {cert_file}")
        print(f"  - Private Key: {key_file}")
        print(f"  - Valid for: 365 days")
        print(f"  - Common Name: localhost")
        
        print("\n" + "="*70)
        print("   IMPORTANT: Browser Security Warning")
        print("="*70)
        print("\nWhen you first visit https://localhost:8000, you'll see:")
        print('  "Your connection is not private" or "Not Secure"')
        print("\nThis is NORMAL for self-signed certificates!")
        print("\nTo proceed:")
        print("  Chrome/Edge: Click 'Advanced' → 'Proceed to localhost (unsafe)'")
        print("  Firefox: Click 'Advanced' → 'Accept the Risk and Continue'")
        print("\nThe certificate is valid, just not signed by a trusted CA.")
        print("="*70 + "\n")
        
    except FileNotFoundError:
        print("\n❌ ERROR: OpenSSL not found!")
        print("\nTo install OpenSSL:")
        print("  1. Download from: https://slproweb.com/products/Win32OpenSSL.html")
        print("  2. Install 'Win64 OpenSSL v3.x.x Light'")
        print("  3. Add to PATH: C:\\Program Files\\OpenSSL-Win64\\bin")
        print("  4. Restart terminal and run this script again")
        print("\nOR use the alternative Python method below:")
        
        # Alternative: Use cryptography library
        try_cryptography_method(cert_file, key_file)
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ ERROR generating certificates: {e}")
        print("Trying alternative method...")
        try_cryptography_method(cert_file, key_file)


def try_cryptography_method(cert_file, key_file):
    """Generate certificates using Python cryptography library as fallback."""
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.primitives import serialization
        import datetime
        
        print("\n✓ Using Python cryptography library...")
        
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
        )
        
        # Generate certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "State"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "City"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Organization"),
            x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.DNSName("127.0.0.1"),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256())
        
        # Write private key
        with open(key_file, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption(),
            ))
        
        # Write certificate
        with open(cert_file, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        print("✓ SSL certificates generated successfully using Python!")
        print(f"  - Certificate: {cert_file}")
        print(f"  - Private Key: {key_file}")
        
    except ImportError:
        print("\n❌ cryptography library not installed!")
        print("Install it with: pip install cryptography")
        sys.exit(1)


if __name__ == "__main__":
    generate_ssl_certificates()
