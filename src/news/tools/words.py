"""ElevenLabs status JSON (saved to a file) -> <take>.json word timings without audio tags.
usage: python3 tools/words.py status.json ep-YYYY-MM-DD/klaus.json"""
import json, sys
w = json.load(open(sys.argv[1]))["media"][0]["words"]
json.dump([[x["text"], x["start"], x["end"]] for x in w if x["type"] == "word" and not x["text"].startswith("[")], open(sys.argv[2], "w"), ensure_ascii=False)
