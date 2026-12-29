from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),

    # Φωτογραφίες σελίδων
    path("images/", views.SiteImageListView.as_view(), name="site_image_list"),
    path("images/<slug:key>/", views.SiteImageUpdateView.as_view(), name="site_image_update"),
    path("images/<slug:key>/restore/", views.SiteImageRestoreView.as_view(),
            name="site_image_restore"),

    # Δειγματολόγιο
    path("swatches/", views.SwatchListView.as_view(), name="swatch_list"),
    path("swatches/new/<slug:collection>/", views.SwatchCreateView.as_view(),
            name="swatch_create"),
    path("swatches/<int:pk>/", views.SwatchUpdateView.as_view(), name="swatch_update"),
    path("swatches/<int:pk>/delete/", views.SwatchDeleteView.as_view(), name="swatch_delete"),
    path("swatches/<int:pk>/move/<slug:direction>/", views.SwatchMoveView.as_view(),
            name="swatch_move"),
]