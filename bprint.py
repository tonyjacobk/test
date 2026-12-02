import os
from flask import Flask
from myapp import report_bp
from nsecodes import nse_bp
from server import bhav_bp
from report_crud import crud_bp
from sector import sector_bp
from show import show_bp
from sudb_updator import sudb_bp

from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.secret_key=os.environ.get('flask_secret')

app.register_blueprint(report_bp)
app.register_blueprint(bhav_bp)
app.register_blueprint(nse_bp,url_prefix="/code")
app.register_blueprint(crud_bp,url_prefix="/crud")
app.register_blueprint(sector_bp,url_prefix="/sector")
app.register_blueprint(show_bp,url_prefix="/show")
app.register_blueprint(sudb_bp,url_prefix="/sudb")


if __name__ == '__main__':
    app.run(host='0.0.0.0',debug=True)


