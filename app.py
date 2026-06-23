from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

@app.route('/')
@app.route('/pbl0203')
def index():
    keyword = request.args.get('keyword')

    # Load data
    desa = pd.read_csv('data/desakel.csv')
    kec = pd.read_csv('data/kec.csv')
    kab = pd.read_csv('data/kabkota.csv')
    prov = pd.read_csv('data/prov.csv')

    # Pastikan semua id jadi string
    desa['id'] = desa['id'].astype(str)
    kec['id'] = kec['id'].astype(str)
    kab['id'] = kab['id'].astype(str)
    prov['id'] = prov['id'].astype(str)

    # Rename kolom yang ada saja (AMAN)
    desa = desa.rename(columns={'nm': 'nama_desa', 'zip': 'kode_pos'})
    kec = kec.rename(columns={'nm': 'nama_kec'})
    kab = kab.rename(columns={'nm': 'nama_kab'})
    prov = prov.rename(columns={'nm': 'nama_prov'})

    # Ambil kode dari ID (hierarki wilayah)
    desa['id_kec'] = desa['id'].str[:8]
    desa['id_kab'] = desa['id'].str[:5]
    desa['id_prov'] = desa['id'].str[:2]

    # ===== JOIN DATA (SUDAH FIX ERROR) =====
    # Join kecamatan
    data = desa.merge(kec[['id', 'nama_kec']], left_on='id_kec', right_on='id', how='left')
    data = data.drop(columns=['id_y']).rename(columns={'id_x': 'id'})

    # Join kabupaten
    data = data.merge(kab[['id', 'nama_kab']], left_on='id_kab', right_on='id', how='left')
    data = data.drop(columns=['id_y']).rename(columns={'id_x': 'id'})

    # Join provinsi
    data = data.merge(prov[['id', 'nama_prov']], left_on='id_prov', right_on='id', how='left')
    data = data.drop(columns=['id_y']).rename(columns={'id_x': 'id'})

    # ===== SEARCH SEMUA KOLOM =====
    if keyword:
        keywords = keyword.lower().split()

        for k in keywords:
            data = data[
                data['nama_desa'].str.lower().str.contains(k, na=False) |
                data['nama_kec'].str.lower().str.contains(k, na=False) |
                data['nama_kab'].str.lower().str.contains(k, na=False) |
                data['nama_prov'].str.lower().str.contains(k, na=False)
            ]

    # Ambil kolom yang ditampilkan
    data = data[['nama_desa', 'nama_kec', 'nama_kab', 'nama_prov', 'kode_pos']]

    # Biar ringan
    data = data.head(100)

    # Convert ke HTML
    tabel = data.to_html(classes='table table-bordered table-striped', index=False)

    return render_template('index.html', tabel=tabel)

if __name__ == '__main__':
    app.run(debug=True)