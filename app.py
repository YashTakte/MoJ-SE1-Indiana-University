from flask import Flask, jsonify
app = Flask(__name__)
@app.route("/")
def hello_world():
    """
    A simple 'Hello World' endpoint to verify the app is running.
    """
    return jsonify({
        "message": "Ministry of Jokes is now open!",
        "version": 0.1
    })

if __name__ == "__main__":
    app.run(debug=True)
