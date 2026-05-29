from django.urls import path
from . import views

app_name = 'poli_app'

urlpatterns = [
    # Halaman
    path('', views.dashboard, name='dashboard'),
    
    # API Endpoints
    path('api/dashboard-stats/', views.get_dashboard_stats, name='dashboard_stats'),
    path('api/dokter-jadwal/', views.get_dokter_jadwal, name='dokter_jadwal'),
    path('api/ambil-antrian/', views.ambil_antrian, name='ambil_antrian'),
    path('api/current-queue/', views.get_current_queue, name='current_queue'),
    path('api/antrian-aktif/<int:poli_id>/', views.get_antrian_aktif, name='antrian_aktif'),
    path('api/update-antrian/', views.update_antrian_status, name='update_antrian'),
    path('api/cari-riwayat/', views.cari_riwayat, name='cari_riwayat'),
]