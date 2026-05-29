from django.db import models
from django.utils import timezone
from datetime import date

class Poli(models.Model):
    """Model untuk Poli Klinik"""
    nama = models.CharField(max_length=100, verbose_name="Nama Poli")
    icon = models.CharField(max_length=50, default='fa-user-md', verbose_name="Icon FontAwesome")
    keterangan = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Poli"
        verbose_name_plural = "Daftar Poli"
        ordering = ['nama']
    
    def __str__(self):
        return self.nama

class Dokter(models.Model):
    """Model untuk Dokter"""
    nama = models.CharField(max_length=200, verbose_name="Nama Dokter")
    gelar = models.CharField(max_length=100, blank=True, verbose_name="Gelar")
    spesialis = models.CharField(max_length=100, verbose_name="Spesialisasi")
    poli = models.ForeignKey(Poli, on_delete=models.CASCADE, related_name='dokters')
    avatar = models.CharField(max_length=10, blank=True, verbose_name="Initial Avatar")
    
    # Jadwal praktik (hari dalam format string)
    jadwal_senin = models.CharField(max_length=50, blank=True, verbose_name="Senin")
    jadwal_selasa = models.CharField(max_length=50, blank=True, verbose_name="Selasa")
    jadwal_rabu = models.CharField(max_length=50, blank=True, verbose_name="Rabu")
    jadwal_kamis = models.CharField(max_length=50, blank=True, verbose_name="Kamis")
    jadwal_jumat = models.CharField(max_length=50, blank=True, verbose_name="Jumat")
    jadwal_sabtu = models.CharField(max_length=50, blank=True, verbose_name="Sabtu")
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Dokter"
        verbose_name_plural = "Data Dokter"
    
    def __str__(self):
        return f"{self.nama} - {self.spesialis}"
    
    def get_jadwal_dict(self):
        """Mengembalikan jadwal dalam bentuk dictionary"""
        return {
            'senin': self.jadwal_senin,
            'selasa': self.jadwal_selasa,
            'rabu': self.jadwal_rabu,
            'kamis': self.jadwal_kamis,
            'jumat': self.jadwal_jumat,
            'sabtu': self.jadwal_sabtu,
        }

class Pasien(models.Model):
    """Model untuk Data Pasien"""
    nik = models.CharField(max_length=16, unique=True, verbose_name="NIK")
    nama = models.CharField(max_length=200, verbose_name="Nama Lengkap")
    email = models.EmailField(verbose_name="Email")
    telepon = models.CharField(max_length=15, blank=True, verbose_name="No. Telepon")
    alamat = models.TextField(blank=True, verbose_name="Alamat")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Pasien"
        verbose_name_plural = "Data Pasien"
    
    def __str__(self):
        return f"{self.nama} ({self.nik})"

class Antrian(models.Model):
    """Model untuk Antrian"""
    STATUS_CHOICES = [
        ('menunggu', 'Menunggu'),
        ('dipanggil', 'Sedang Diperiksa'),
        ('selesai', 'Selesai'),
        ('batal', 'Batal'),
    ]
    
    nomor_antrian = models.IntegerField(verbose_name="Nomor Antrian")
    pasien = models.ForeignKey(Pasien, on_delete=models.CASCADE, related_name='antrians')
    poli = models.ForeignKey(Poli, on_delete=models.CASCADE, related_name='antrians')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    tanggal = models.DateField(default=date.today, verbose_name="Tanggal")
    waktu_ambil = models.DateTimeField(auto_now_add=True)
    waktu_panggil = models.DateTimeField(blank=True, null=True)
    waktu_selesai = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Antrian"
        verbose_name_plural = "Daftar Antrian"
        ordering = ['tanggal', 'nomor_antrian']
        unique_together = ['tanggal', 'poli', 'nomor_antrian']
    
    def __str__(self):
        return f"Antrian {self.nomor_antrian} - {self.poli.nama} - {self.tanggal}"

class Pemeriksaan(models.Model):
    """Model untuk Riwayat Pemeriksaan"""
    pasien = models.ForeignKey(Pasien, on_delete=models.CASCADE, related_name='pemeriksaans')
    antrian = models.OneToOneField(Antrian, on_delete=models.CASCADE, related_name='pemeriksaan')
    dokter = models.ForeignKey(Dokter, on_delete=models.SET_NULL, null=True, related_name='pemeriksaans')
    poli = models.ForeignKey(Poli, on_delete=models.CASCADE)
    diagnosa = models.TextField(verbose_name="Diagnosa")
    tindakan = models.TextField(blank=True, verbose_name="Tindakan")
    resep_obat = models.TextField(blank=True, verbose_name="Resep Obat")
    keterangan = models.TextField(blank=True)
    tanggal_pemeriksaan = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Pemeriksaan"
        verbose_name_plural = "Riwayat Pemeriksaan"
        ordering = ['-tanggal_pemeriksaan']
    
    def __str__(self):
        return f"Pemeriksaan {self.pasien.nama} - {self.tanggal_pemeriksaan.strftime('%Y-%m-%d')}"