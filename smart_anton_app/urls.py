from django.urls import path
from . import views 

app_name = 'smart_anton_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.products, name='products'),
    path('products/redbin/', views.redbin_detail, name='redbin_detail'),
    path('products/4m/', views.four_m_detail, name='four_m_detail'),
    path('products/dojo-2-0/', views.dojo_detail, name='dojo_detail'),
    path('products/crm/', views.crm_detail, name='crm_detail'),
    path('products/wms/', views.wms_detail, name='wms_detail'),
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('contact_view/', views.contact_view, name='contact'),
    # PWA Service Worker & Manifest
    path('sw.js', views.service_worker, name='service_worker'),
    path('manifest.json', views.manifest_json, name='manifest'),
]