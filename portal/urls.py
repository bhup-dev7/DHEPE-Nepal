from django.contrib import admin
from django.urls import path

from hub import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("review-file/<int:pk>/", views.preview, name="preview"),
    path("files/<int:pk>/", views.download),
    path("sitemap.xml", views.sitemap),
    path("robots.txt", views.robots),
    path("", views.home),
    path("<str:lang>/", views.page),
    path("<str:lang>/<slug:area>/", views.page),
    path("<str:lang>/<slug:area>/<slug:key>/", views.page),
]
