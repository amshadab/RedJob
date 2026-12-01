import socket
import ipaddress
from urllib.parse import urlparse

def validate_url_format(url:str):
    try:
        parsed_url=urlparse(url)
        parsed_url.port
    except ValueError:
        raise ValueError("Invalid URL or port number")
    
    if parsed_url.scheme not in ["http","https"]:
        raise ValueError("Only HTTP and HTTPS URLs are allowed")
    
    if not parsed_url.hostname:
        raise ValueError("Invalid URL: hostname is missing")
    
    if parsed_url.username or parsed_url.password:
        raise ValueError("URLs containing credentials are not allowed")
    
    return parsed_url

def validate_public_host(parsed_url):
    hostname = parsed_url.hostname
    
    try:
        ip_addresses=socket.getaddrinfo(hostname,parsed_url.port or (443 if parsed_url.scheme=="https" else 80),
                                      type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise ValueError("Unable to resolve website hostname")
    
    for address_info in ip_addresses:
        ip = ipaddress.ip_address(address_info[4][0])
        
        if not ip.is_global:
            raise ValueError("This website resolves to a non-public IP address")
    return True