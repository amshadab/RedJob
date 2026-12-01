from server.services.url_validation_service import (
    validate_url_format,
    validate_public_host
)


def test_valid_url():
    parsed_url = validate_url_format("https://example.com")

    assert parsed_url.hostname == "example.com"


def test_public_host():
    parsed_url = validate_url_format("https://example.com")

    assert validate_public_host(parsed_url) is True
    
def test_invalid_protocol():
    try:
        validate_url_format("ftp://example.com")
        assert False, "Invalid protocol should be rejected"

    except ValueError:
        assert True

def test_url_with_credentials():
    try:
        validate_url_format("https://user:password@example.com")
        assert False, "URLs containing credentials should be rejected"

    except ValueError:
        assert True

def test_private_ip_blocked():
    parsed_url = validate_url_format("http://192.168.1.1")

    try:
        validate_public_host(parsed_url)
        assert False, "Private IP addresses should be blocked"

    except ValueError:
        assert True

def test_missing_hostname():
    try:
        validate_url_format("https:///")
        assert False, "URL without hostname should be rejected"

    except ValueError:
        assert True

def test_invalid_port_number():
    try:
        validate_url_format("https://example.com:99999")
        assert False, "Invalid port should be rejected"

    except ValueError:
        assert True


def test_invalid_port_text():
    try:
        validate_url_format("https://example.com:abc")
        assert False, "Non-numeric port should be rejected"

    except ValueError:
        assert True