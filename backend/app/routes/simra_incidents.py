from flask import Flask, Blueprint, jsonify, request
from flask_cors import CORS, cross_origin
from app.utils.database import get_simra_incidents  # database.py'den get_simra_incidents import edildi
from dotenv import load_dotenv
import os

# Flask uygulaması ve Blueprint kurulumu
load_dotenv()

bp = Blueprint("simra_incidents", __name__)

@bp.route("/simra_incidents", methods=["GET"])
@cross_origin()
def simra_incidents():
    try:
        # database.py'deki get_simra_incidents fonksiyonunu çağır
        incidents = get_simra_incidents()
        
        # Eğer veri alınamazsa hata döndür
        if not incidents:
            return jsonify({"error": "No data found"}), 404

        # JSON formatında döndür
        return jsonify(incidents)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
