"""
CariesGuard AI - Prediction Views
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .serializers import PredictionRequestSerializer
from .services import predict_caries, resolve_model_path


class PredictionView(APIView):
    """
    POST /api/predict/

    Accepts participant assessment features (either direct 8 NHANES features
    or friendly React frontend fields), invokes the trained Logistic Regression
    pipeline, and returns the classification output, caries probability,
    risk score, and official research disclaimer.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PredictionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "error": "Validation failed",
                    "details": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        validated_data = serializer.validated_data

        # Execute prediction through service layer
        success, result = predict_caries(validated_data)

        if not success:
            return Response(
                result,
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        return Response(result, status=status.HTTP_200_OK)


class ModelStatusView(APIView):
    """
    GET /api/model-status/

    Returns the health status and resolution path of the trained model artifact.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        model_path = resolve_model_path()
        available = model_path is not None and model_path.exists()
        return Response({
            "model_name": "Logistic Regression Classifier",
            "model_version": "CariesGuard-LR-v1.0 (NHANES 2017-2018)",
            "model_available": available,
            "resolved_path": str(model_path) if model_path else None,
            "expected_features": [
                "RIDAGEYR",
                "RIAGENDR",
                "DMDHHSIZ",
                "INDFMPIR",
                "OHQ030",
                "OHQ033",
                "OHQ770",
                "OHQ845"
            ]
        }, status=status.HTTP_200_OK)
