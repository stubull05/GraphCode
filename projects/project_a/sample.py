def parse_data(raw):
    cleaned = clean(raw)
    return transform(cleaned)


def clean(data):
    return data.strip()


def transform(data):
    return data.upper()


def validate(data):
    if not data:
        raise ValueError("empty input")
    return True


def main():
    validate("  hello world  ")
    result = parse_data("  hello world  ")
    print(result)

def new_fn(): pass
