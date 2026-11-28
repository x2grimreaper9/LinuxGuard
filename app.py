
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>LinuxGuard</h1>
    <p>Linux Security Monitoring and Auditing System</p>
    <p>Status: Application Running</p>
    """

if __name__ == "__main__":
    app.run(debug=True)
