from django.urls import path
from django.views.generic import TemplateView

from . import views


app_name = "career"

urlpatterns = [
    path("workbook/gis-sample-audit/", TemplateView.as_view(
        template_name="career/sample_audit.html"
    ), name="sample_audit"),
    path("", views.career_home, name="home"),
    path(
        "article/<slug:slug>/",
        views.article_detail,
        name="article_detail",
    ),
]