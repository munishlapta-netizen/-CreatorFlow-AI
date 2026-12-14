from flask import Flask
import sys
import os

app = Flask(__name__)

@app.route('/')
def home():
    return "CreatorFlow-AI initialized"

def main():
    print("CreatorFlow-AI initialized")

if __name__ == "__main__":
    main()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
