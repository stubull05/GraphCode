import requests

API = "http://localhost:8000"

def get_calls(function):
    return requests.get(f"{API}/calls?function={function}").json()

def trace_path(function):
    return requests.get(f"{API}/trace?function={function}").json()

def who_calls(function):
    return get_calls(function)
