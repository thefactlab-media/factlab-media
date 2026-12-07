#!/usr/bin/env python3
"""Minimal Gemini API client.

The key is ALWAYS sent as the `?key=` URL parameter, never in the
x-goog-api-key header: in this cloud environment the proxy overwrites that
header with a stale network secret, so header auth fails with 401.

Usage:
  python3 gemini.py "your prompt"            # text answer to stdout
  python3 gemini.py -m gemini-2.5-pro "..."  # pick a model
  python3 gemini.py --list                   # list available models
  echo "prompt" | python3 gemini.py -        # prompt from stdin
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"


def _url(path, **params):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY is not set")
    params["key"] = key
    return f"{BASE}/{path}?{urllib.parse.urlencode(params)}"


def _call(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # Never echo the URL: it contains the key.
        sys.exit(f"Gemini HTTP {e.code}: {e.read().decode(errors='replace')[:2000]}")


def generate(prompt, model="gemini-2.5-flash", system=None, json_mode=False):
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    if json_mode:
        body["generationConfig"] = {"responseMimeType": "application/json"}
    out = _call(_url(f"models/{model}:generateContent"), body)
    parts = out.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts)


def list_models():
    return [m["name"].split("/", 1)[1] for m in _call(_url("models", pageSize=1000)).get("models", [])]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("-m", "--model", default="gemini-2.5-flash")
    ap.add_argument("-s", "--system")
    ap.add_argument("--json", action="store_true", help="ask for a JSON response")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(list_models()))
    else:
        p = sys.stdin.read() if a.prompt in (None, "-") else a.prompt
        print(generate(p, a.model, a.system, a.json))
