from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('lineup/', views.lineup, name='lineup'),
    path('lineup/<slug:category_slug>/', views.lineup, name='lineup_by_category'),
    path('truck/<int:pk>/', views.truck_detail, name='truck_detail'),
    path('trucks/<int:pk>/', views.truck_detail, name='truck_detail_alias'),
    path('technology/', views.technology, name='technology'),
    path('financing/', views.financing_view, name='financing'),
    path('dc-charging/', views.dc_charging_view, name='dc_charging'),
    path('quote/', views.get_quote, name='get_quote'),
    path('inquire/', views.inquiry_view, name='inquiry'),
]