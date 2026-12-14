from flask import Flask, render_template

from web.routes.health import health_bp
from web.routes.api import api_bp
from web.routes.reports import reports_bp


app = Flask(__name__)

app.config["SECRET_KEY"] = "health-analyzer-secret-key"


# ==========================================
# Register Routes
# ==========================================

app.register_blueprint(health_bp)
app.register_blueprint(api_bp)
app.register_blueprint(reports_bp)


# ==========================================
# Dashboard
# ==========================================

@app.get("/")
def home():
    return render_template("dashboard.html")


# ==========================================
# Run Application
# ==========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )