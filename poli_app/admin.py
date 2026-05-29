from django.contrib import admin
from .models import Poli, Dokter, Pasien, Antrian, Pemeriksaan

@admin.register(Poli)
class PoliAdmin(admin.ModelAdmin):
    list_display = ['nama', 'is_active']

@admin.register(Dokter)
class DokterAdmin(admin.ModelAdmin):
    list_display = ['nama', 'spesialis', 'poli']

@admin.register(Pasien)
class PasienAdmin(admin.ModelAdmin):
    list_display = ['nik', 'nama', 'email']

@admin.register(Antrian)
class AntrianAdmin(admin.ModelAdmin):
    list_display = ['nomor_antrian', 'pasien', 'poli', 'status', 'tanggal']

@admin.register(Pemeriksaan)
class PemeriksaanAdmin(admin.ModelAdmin):
    list_display = ['pasien', 'poli', 'dokter', 'tanggal_pemeriksaan']