import argparse

def audit(line):
    parts = [x.strip() for x in line.split(";")]
    first = parts[0]
    if "=" not in first:
        raise ValueError("missing cookie name=value pair")
    attrs = {p.split("=", 1)[0].lower(): p.split("=", 1)[1] if "=" in p else True for p in parts[1:]}
    issues = []
    if "secure" not in attrs: issues.append("missing Secure")
    if "httponly" not in attrs: issues.append("missing HttpOnly")
    if "samesite" not in attrs: issues.append("missing SameSite")
    if str(attrs.get("samesite", "")).lower() == "none" and "secure" not in attrs:
        issues.append("SameSite=None requires Secure")
    return {"cookie": first.split("=", 1)[0], "attributes": attrs, "issues": issues}

def main():
    p = argparse.ArgumentParser(description="Inspect Set-Cookie header attributes.")
    p.add_argument("headers", nargs="*")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        assert "missing Secure" in audit("sid=x; HttpOnly")["issues"]
        print("self-test: OK")
        return
    if not a.headers: p.error("provide one or more Set-Cookie values")
    for header in a.headers:
        try: print(audit(header))
        except ValueError as exc: p.error(str(exc))

if __name__ == "__main__":
    main()
