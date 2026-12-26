from django.contrib import admin
from django.urls import path

from hub import book, views
from hub.community import calendar
from hub.copd import views as copd
from hub.local_preview import enter
from hub.photography import photo

urlpatterns = [
    path("local-preview/", enter),
    path("education/<int:pk>/<str:part>/<int:number>/", book.image),
    path("review/site/<str:lang>/", views.studio),
    path("review/site/<str:lang>/<slug:area>/", views.studio),
    path("review/site/<str:lang>/<slug:area>/<slug:key>/", views.studio),
    path("<str:lang>/calendar/<int:pk>/", calendar),
    path("photos/<int:pk>/<int:size>.<str:fmt>", photo, name="photograph"),
    path("review/copd/<str:lang>/<int:pk>/", copd.preview, name="copd-preview"),
    path("copd-media/<int:pk>/<str:slot>/", copd.media, name="copd-media"),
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

handler400 = views.error_page(400)
handler403 = views.error_page(403)
handler404 = views.error_page(404)
handler500 = views.error_page(500)
