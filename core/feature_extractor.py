import re
from urllib.parse import urlparse

SHORTENING_SERVICES = (
    r"bit\.ly|goo\.gl|shorte\.st|go2l\.ink|x\.co|ow\.ly|t\.co|tinyurl|tr\.im|is\.gd|cli\.gs|"
    r"yfrog\.com|migre\.me|ff\.im|tiny\.cc|url4\.eu|twit\.ac|su\.pr|twurl\.nl|snipurl\.com|"
    r"short\.to|BudURL\.com|ping\.fm|post\.ly|Just\.as|bkite\.com|snipr\.com|fic\.kr|loopt\.us|"
    r"doiop\.com|short\.ie|kl\.am|wp\.me|rubyurl\.com|om\.ly|to\.ly|bit\.do|lnkd\.in|db\.tt|"
    r"qr\.ae|adf\.ly|bitly\.com|cur\.lv|tinyurl\.com|ity\.im|q\.gs|po\.st|bc\.vc|twitthis\.com|"
    r"u\.to|j\.mp|buzurl\.com|cutt\.us|u\.bb|yourls\.org|prettylinkpro\.com|scrnch\.me|"
    r"filoops\.info|vzturl\.com|qr\.net|1url\.com|tweez\.me|v\.gd|link\.zip\.net"
)

FEATURE_COLUMNS = [
    "length_url", "length_hostname", "ip", "nb_dots", "nb_hyphens",
    "nb_at", "nb_qm", "nb_and", "nb_eq", "nb_underscore",
    "nb_slash", "nb_www", "nb_com", "https_token",
    "ratio_digits_url", "ratio_digits_host", "nb_subdomains",
    "prefix_suffix", "shortening_service"
]

def extract_url_features(url: str) -> dict:
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)
    hostname = parsed.netloc.lower()
    if ":" in hostname:
        hostname = hostname.split(":")[0]

    ip_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
    has_ip = 1 if re.match(ip_pattern, hostname) else 0

    digits_url = sum(c.isdigit() for c in url)
    digits_host = sum(c.isdigit() for c in hostname)
    ratio_digits_url = digits_url / len(url) if len(url) > 0 else 0.0
    ratio_digits_host = digits_host / len(hostname) if len(hostname) > 0 else 0.0

    nb_subdomains = hostname.count(".")
    prefix_suffix = 1 if "-" in hostname else 0
    shortening = 1 if re.search(SHORTENING_SERVICES, url, re.IGNORECASE) else 0
    https_token = 0 if parsed.scheme == "https" else 1

    return {
        "length_url": len(url),
        "length_hostname": len(hostname),
        "ip": has_ip,
        "nb_dots": url.count("."),
        "nb_hyphens": url.count("-"),
        "nb_at": url.count("@"),
        "nb_qm": url.count("?"),
        "nb_and": url.count("&"),
        "nb_eq": url.count("="),
        "nb_underscore": url.count("_"),
        "nb_slash": url.count("/"),
        "nb_www": url.lower().count("www"),
        "nb_com": url.lower().count(".com"),
        "https_token": https_token,
        "ratio_digits_url": ratio_digits_url,
        "ratio_digits_host": ratio_digits_host,
        "nb_subdomains": nb_subdomains,
        "prefix_suffix": prefix_suffix,
        "shortening_service": shortening,
    }