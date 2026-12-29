from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Web Agent Firewall is running!"

if __name__ == "__main__":
    app.run(debug=True)

# this is for just checking from vaishna's lap