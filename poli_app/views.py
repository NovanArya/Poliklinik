from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import date
import json

from .models import Poli, Dokter, Pasien, Antrian, Pemeriksaan

def dashboard(request):
    return render(request, 'poli_app/index.html')

def get_dashboard_stats(request):
    polis = Poli.objects.filter(is_active=True)
    stats = []
    for poli in polis:
        antrian_hari_ini = Antrian.objects.filter(poli=poli, tanggal=date.today())
        stats.append({
            'id': poli.id,
            'nama': poli.nama,
            'icon': poli.icon,
            'total_antrian': antrian_hari_ini.count(),
            'selesai': antrian_hari_ini.filter(status='selesai').count(),
        })
    return JsonResponse({'stats': stats})

def get_dokter_jadwal(request):
    hari = request.GET.get('hari', 'senin')
    dokters = Dokter.objects.filter(is_active=True)
    jadwal = []
    for dokter in dokters:
        jam = getattr(dokter, f'jadwal_{hari}', '')
        if jam:
            jadwal.append({
                'id': dokter.id,
                'nama': dokter.nama,
                'gelar': dokter.gelar,
                'spesialis': dokter.spesialis,
                'poli': dokter.poli.nama,
                'poli_id': dokter.poli.id,
                'jam_praktik': jam,
            })
    return JsonResponse({'jadwal': jadwal})

@csrf_exempt
@require_http_methods(["POST"])
def ambil_antrian(request):
    try:
        data = json.loads(request.body)
        poli_id = data.get('poli_id')
        nik = data.get('nik')
        nama = data.get('nama')
        email = data.get('email')
        telepon = data.get('telepon', '')
        alamat = data.get('alamat', '')
        
        if not all([poli_id, nik, nama, email]):
            return JsonResponse({'error': 'Data tidak lengkap'}, status=400)
        
        if len(nik) != 16 or not nik.isdigit():
            return JsonResponse({'error': 'NIK harus 16 digit angka'}, status=400)
        
        pasien, created = Pasien.objects.get_or_create(
            nik=nik,
            defaults={'nama': nama, 'email': email, 'telepon': telepon, 'alamat': alamat}
        )
        
        if not created:
            pasien.nama = nama
            pasien.email = email
            pasien.telepon = telepon
            pasien.alamat = alamat
            pasien.save()
        
        poli = get_object_or_404(Poli, id=poli_id)
        last_antrian = Antrian.objects.filter(poli=poli, tanggal=date.today()).order_by('-nomor_antrian').first()
        new_number = (last_antrian.nomor_antrian + 1) if last_antrian else 1
        
        antrian = Antrian.objects.create(
            nomor_antrian=new_number,
            pasien=pasien,
            poli=poli,
            status='menunggu',
            tanggal=date.today()
        )
        
        return JsonResponse({
            'success': True,
            'nomor_antrian': new_number,
            'poli': poli.nama,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def get_current_queue(request):
    nik = request.GET.get('nik')
    if not nik:
        return JsonResponse({'queue': None})
    try:
        pasien = Pasien.objects.get(nik=nik)
        antrian_aktif = Antrian.objects.filter(
            pasien=pasien, tanggal=date.today(), status__in=['menunggu', 'dipanggil']
        ).first()
        if antrian_aktif:
            return JsonResponse({
                'queue': {
                    'nomor_antrian': antrian_aktif.nomor_antrian,
                    'poli': antrian_aktif.poli.nama,
                    'poli_id': antrian_aktif.poli.id,
                    'status': antrian_aktif.status,
                }
            })
        return JsonResponse({'queue': None})
    except Pasien.DoesNotExist:
        return JsonResponse({'queue': None})

def get_antrian_aktif(request, poli_id):
    antrian = Antrian.objects.filter(
        poli_id=poli_id, tanggal=date.today(), status='dipanggil'
    ).first()
    if antrian:
        return JsonResponse({'nomor_antrian': antrian.nomor_antrian})
    return JsonResponse({'nomor_antrian': None})

@csrf_exempt
@require_http_methods(["POST"])
def update_antrian_status(request):
    try:
        data = json.loads(request.body)
        poli_id = data.get('poli_id')
        action = data.get('action')
        
        antrians = Antrian.objects.filter(poli_id=poli_id, tanggal=date.today()).order_by('nomor_antrian')
        
        if action == 'next':
            current = antrians.filter(status='dipanggil').first()
            if current:
                current.status = 'selesai'
                current.save()
            next_antrian = antrians.filter(status='menunggu').first()
            if next_antrian:
                next_antrian.status = 'dipanggil'
                next_antrian.save()
                return JsonResponse({'success': True, 'nomor_antrian': next_antrian.nomor_antrian})
        elif action == 'prev':
            current = antrians.filter(status='dipanggil').first()
            if current:
                prev_antrian = antrians.filter(nomor_antrian__lt=current.nomor_antrian, status='selesai').order_by('-nomor_antrian').first()
                if prev_antrian:
                    current.status = 'menunggu'
                    current.save()
                    prev_antrian.status = 'dipanggil'
                    prev_antrian.save()
                    return JsonResponse({'success': True, 'nomor_antrian': prev_antrian.nomor_antrian})
        return JsonResponse({'success': False})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def cari_riwayat(request):
    keyword = request.GET.get('q', '')
    if not keyword:
        return JsonResponse({'riwayat': []})
    
    pasiens = Pasien.objects.filter(nik__icontains=keyword) | Pasien.objects.filter(nama__icontains=keyword)
    results = []
    for pasien in pasiens:
        for periksa in pasien.pemeriksaans.all():
            results.append({
                'nik': pasien.nik,
                'nama': pasien.nama,
                'poli': periksa.poli.nama,
                'dokter': periksa.dokter.nama if periksa.dokter else '-',
                'diagnosa': periksa.diagnosa,
                'obat': periksa.resep_obat,
                'tanggal': periksa.tanggal_pemeriksaan.strftime('%Y-%m-%d %H:%M')
            })
    return JsonResponse({'riwayat': results})