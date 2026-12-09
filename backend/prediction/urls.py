"""
CariesGuard AI - Prediction App URL Routing
"""

from django.urls import path
from .views import PredictionView, ModelStatusView

urlpatterns = [
    path('predict/', PredictionView.as_view(), name='predict'),
    path('model-status/', ModelStatusView.as_view(), name='model_status'),
]

