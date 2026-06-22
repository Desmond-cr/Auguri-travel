from dotenv import load_dotenv
import os

from src.app import create_app


load_dotenv()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = create_app(base_dir=BASE_DIR)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True,
    )

