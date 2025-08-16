from flask import Flask
from flask_cors import CORS
from werkzeug.datastructures import FileStorage
from flask_restx import Api, Resource, Namespace, reqparse
from utils.video_utils import download_video, delete_file
from utils.prediction_utils import sequence_prediction, explain_deepfake_video
from utils.upload_utils import upload

app = Flask(__name__)
CORS(app)

api = Api(
    app=app,
    version="1.0",
    title="Deepfake Detection API",
    description="this is deepfake description"
)

video_upload_request = reqparse.RequestParser()
video_upload_request.add_argument(
    name="video",
    type=FileStorage,
    location="files",
    required=True,
    help="video file required..."
)

video_request = reqparse.RequestParser()
video_request.add_argument(
    name="url",
    type=str,
    required=True,
    help="video url required..."
)

predict_ns = Namespace(
    name="Predict Namespace",
    path="/api/v1/predict"
)

@predict_ns.route("/")
class PredClass(Resource):

    @predict_ns.expect(video_request)
    def post(self):
        print("Starting prediction...................................")

        args = video_request.parse_args()
        video = args['url']

        filepath = download_video(video)

        model_path="models/video.keras"

        score = sequence_prediction(filepath, model_path)
        predicted_class = 'FAKE' if score >= 0.5 else 'REAL'
        confidence = score if score >= 0.5 else 1 - score

        result = explain_deepfake_video(
            sequence_model_path=model_path, 
            video_path=filepath,
            output_dir="output",
            create_overlay=True,
            overlay_mode="repeat_analysis"
        )
        print(result)
        
        # delete_file(filepath)

        # video_url = upload(result['overlay_video_path'])

        return {
            # "output_url" : video_url,
            'predicted_class': predicted_class,
            'confidence': confidence[0],
        }
    

@predict_ns.route("/file")
class PrClass(Resource):
    @predict_ns.expect(video_upload_request)
    def post(self):
        return {'hello': 'world'}

api.add_namespace(predict_ns)

if __name__ == "__main__":
    app.run(debug=True, port=5050)
