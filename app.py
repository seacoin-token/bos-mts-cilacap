import streamlit as st, datetime, re, io
from export_bos import export_excel_bos, export_pdf_bos
try:
    from supabase import create_client
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception:
    supabase = None

def load_trx():
    if supabase:
        try:
            res = supabase.table("bos_transaksi").select("*").order("id", desc=True).execute()
            out=[]
            for r in res.data:
                out.append({"no_nota":r["no_nota"],"tgl":r["tgl"],"toko":r["toko"],"ket":r["ket"],"nominal":r["nominal"],"kategori":r["kategori"],"sumber":r["sumber"],"foto":None})
            return out
        except Exception as e:
            st.warning(f"Supabase belum konek: {e}")
            return []
    return []

def save_trx(t):
    if supabase:
        try:
            supabase.table("bos_transaksi").insert({"no_nota":t["no_nota"],"tgl":t["tgl"],"toko":t["toko"],"ket":t["ket"],"nominal":t["nominal"],"kategori":t["kategori"],"sumber":t["sumber"]}).execute()
            return True
        except Exception as e:
            st.error(f"Gagal simpan ke Supabase: {e}")
            return False
    return False

st.set_page_config(page_title="BOS MTs Muhammadiyah Cilacap", page_icon="🏫", layout="wide")
st.markdown("<style>.block-container{max-width:520px!important;margin:auto!important;padding:10px!important} .stButton>button{border-radius:14px!important;font-weight:700!important;height:56px!important} .header-box{background:linear-gradient(135deg,#0B2C4A,#14532D);color:#fff;border-radius:20px;padding:18px}</style>", unsafe_allow_html=True)
SEKOLAH={"nama":"MTs Muhammadiyah Cilacap","nsm":"121233010015","npsn":"20363356","alamat":"Jl. Slamet No.11, Cilacap","kepala":"Siswoyo, S.Pd.I","bendahara":"Tri Wahyuningsih, S.Pd","tahun":"2026"}
if "trx" not in st.session_state: st.session_state.trx = load_trx()
if "page" not in st.session_state: st.session_state.page="HOME"
if "form" not in st.session_state: st.session_state.form={"toko":"","ket":"","nominal":0,"tgl":datetime.date.today(),"kategori":"Belanja Barang","sumber":"BOS Reguler"}
if "foto_bytes" not in st.session_state: st.session_state.foto_bytes=None
if "ocr_text" not in st.session_state: st.session_state.ocr_text=""
if "pagu" not in st.session_state: st.session_state.pagu=120000000
pagu=st.session_state.pagu
total_keluar=sum([t["nominal"] for t in st.session_state.trx])
sisa=pagu-total_keluar
no_nota=f"BOS-{SEKOLAH['tahun']}-{len(st.session_state.trx)+1:04d}"
filter_bulan=st.selectbox("Filter Bulan", [f"2026-{m:02d}" for m in range(1,13)], index=datetime.date.today().month-1)
filtered=[t for t in st.session_state.trx if t["tgl"].startswith(filter_bulan)]
total_bulan=sum([t["nominal"] for t in filtered])
st.markdown(f"<div class='header-box'><h1>BOS Mobile</h1><p>{SEKOLAH['nama']}</p><p>NSM {SEKOLAH['nsm']} - NPSN {SEKOLAH['npsn']}</p><p>{SEKOLAH['alamat']}</p><p>Kepala: {SEKOLAH['kepala']} - Bendahara: {SEKOLAH['bendahara']}</p></div>", unsafe_allow_html=True)
if supabase: st.success("Tersambung ke Supabase - Data Tersimpan Permanen")
else: st.warning("Belum tersambung Supabase - Pakai data lokal")
c1,c2=st.columns(2); c1.metric("Total Nota", f"{len(st.session_state.trx)} Nota"); c2.metric("Total Keluar", f"Rp {total_keluar:,}")
c3,c4=st.columns(2); c3.metric("Pagu BOS", f"Rp {pagu:,}"); c4.metric("Sisa Dana", f"Rp {sisa:,}")
MENUS=[("Dashboard","Ringkasan"),("Scan Nota","Foto nota"),("Daftar Transaksi","Semua nota"),("Laporan BOS","BKU + K7a"),("Pengaturan","Data sekolah")]
if st.session_state.page=="HOME":
    st.markdown("### Menu Utama")
    for i in range(0,len(MENUS),2):
        cols=st.columns(2)
        for j in range(2):
            if i+j < len(MENUS):
                title,sub=MENUS[i+j]
                with cols[j]:
                    st.write(f"**{title}** - {sub}")
                    if st.button(f"Buka {title}", key=f"m_{title}", width="stretch"): st.session_state.page=title; st.rerun()
else:
    if st.button("Kembali", width="stretch"): st.session_state.page="HOME"; st.rerun()
    p=st.session_state.page; st.markdown(f"## {p}")
    if p=="Dashboard":
        st.write(f"Total: {len(st.session_state.trx)} nota | Bulan {filter_bulan}: Rp {total_bulan:,} | Sisa Rp {sisa:,}")
        for k in ["Belanja Barang","Belanja Jasa","Belanja Modal","Belanja Pegawai","Belanja Lainnya"]:
            st.write(f"{k} - Rp {sum([x['nominal'] for x in filtered if x['kategori']==k]):,}")
    elif p=="Scan Nota":
        st.write(f"No Nota Berikutnya: **{no_nota}**")
        foto=st.camera_input("Foto Nota Pakai Kamera HP", key="cam_nota")
        up=st.file_uploader("Atau Pilih Foto dari Galeri", type=["jpg","jpeg","png"])
        img_file=foto or up
        if img_file:
            st.session_state.foto_bytes=img_file.getvalue(); st.image(st.session_state.foto_bytes, width=320)
            if st.button("Baca Nota Otomatis (OCR)", width="stretch"):
                try:
                    import pytesseract
                    from PIL import Image
                    img=Image.open(io.BytesIO(st.session_state.foto_bytes))
                    txt=pytesseract.image_to_string(img, lang="ind+eng")
                    st.session_state.ocr_text=txt
                    angkas=[int(x.replace(".","").replace(",","")) for x in re.findall(r"(\d{1,3}(?:\.\d{3})+)", txt) if int(x.replace(".","").replace(",",""))>1000]
                    nominal=max(angkas) if angkas else 0
                    lines=[l.strip() for l in txt.splitlines() if len(l.strip())>3 and "nota" not in l.lower()]
                    toko=lines[0][:40] if lines else ""; ket=" ".join(lines[1:3])[:80] if len(lines)>1 else "Belanja BOS"
                    st.session_state.form.update({"toko":toko,"ket":ket,"nominal":nominal})
                    st.success(f"OCR berhasil! Toko: {toko} | Nominal: Rp {nominal:,}")
                except Exception as e: st.warning(f"OCR belum jalan: {e} - Isi manual saja Bos.")
            if st.session_state.ocr_text: st.text_area("Hasil OCR", st.session_state.ocr_text, height=120)
        st.session_state.form["toko"]=st.text_input("Toko (Sesuai Nota)", st.session_state.form["toko"])
        st.session_state.form["ket"]=st.text_input("Keterangan Nota", st.session_state.form["ket"])
        st.session_state.form["nominal"]=st.number_input("Nominal (Rp)", value=st.session_state.form["nominal"])
        st.session_state.form["tgl"]=st.date_input("Tanggal Nota", st.session_state.form["tgl"])
        st.session_state.form["kategori"]=st.selectbox("Kategori BOS", ["Belanja Barang","Belanja Jasa","Belanja Modal","Belanja Pegawai","Belanja Lainnya"])
        st.session_state.form["sumber"]=st.selectbox("Sumber Dana", ["BOS Reguler","BOS Kinerja","Dana Lainnya"])
        if st.button("SIMPAN JADI BUKTI TRANSAKSI BOS", width="stretch"):
            if not st.session_state.form["nominal"] or not st.session_state.form["toko"]: st.warning("Nominal dan Toko wajib diisi!")
            else:
                new_t={"no_nota":no_nota,"tgl":str(st.session_state.form["tgl"]),"toko":st.session_state.form["toko"],"ket":st.session_state.form["ket"],"nominal":st.session_state.form["nominal"],"kategori":st.session_state.form["kategori"],"sumber":st.session_state.form["sumber"],"foto":st.session_state.foto_bytes}
                if supabase: save_trx(new_t)
                st.session_state.trx.insert(0, new_t)
                st.session_state.form={"toko":"","ket":"","nominal":0,"tgl":datetime.date.today(),"kategori":"Belanja Barang","sumber":"BOS Reguler"}
                st.success(f"Nota {no_nota} berhasil disimpan ke Supabase!"); st.session_state.page="Daftar Transaksi"; st.rerun()
    elif p=="Daftar Transaksi":
        st.write(f"Total: Rp {total_keluar:,} | Bulan {filter_bulan}: Rp {total_bulan:,}")
        for t in st.session_state.trx:
            with st.container(border=True):
                st.write(f"**{t['no_nota']}** - {t['tgl']} - {t['toko']}"); st.write(f"{t['ket']} | {t['kategori']} | {t['sumber']}"); st.write(f"**Rp {t['nominal']:,}**")
                if t.get("foto"): st.image(t["foto"], width=280)
    elif p=="Laporan BOS":
        st.write(f"Sekolah: {SEKOLAH['nama']} - NSM {SEKOLAH['nsm']} - NPSN {SEKOLAH['npsn']} - {SEKOLAH['alamat']}")
        st.write(f"Kepala: {SEKOLAH['kepala']} - Bendahara: {SEKOLAH['bendahara']} - Bulan {filter_bulan} - ERKAM Kemenag")
        st.write(f"Pagu Rp {pagu:,} - Keluar Rp {total_bulan:,} - Sisa Rp {sisa:,}")
        st.write("**BKU**")
        for t in filtered: st.write(f"{t['no_nota']} | {t['tgl']} | {t['toko']} | Rp {t['nominal']:,}")
        st.write(f"**TOTAL: Rp {total_bulan:,}**")
        st.write("**K7a**")
        for k in ["Belanja Barang","Belanja Jasa","Belanja Modal","Belanja Pegawai","Belanja Lainnya"]:
            st.write(f"{k} - Rp {sum([x['nominal'] for x in filtered if x['kategori']==k]):,}")
        st.write("**Export Laporan:**")
        st.download_button("Download CSV - Untuk ERKAM", ",".join(["Sekolah,NSM,NPSN,No Nota,Tanggal,Toko,Keterangan,Kategori,Nominal"] + [f"{SEKOLAH['nama']},{SEKOLAH['nsm']},{SEKOLAH['npsn']},{t['no_nota']},{t['tgl']},{t['toko']},{t['ket']},{t['kategori']},{t['nominal']}" for t in st.session_state.trx]), file_name="Laporan-BOS-MTs-Muhammadiyah-Cilacap.csv", width="stretch")
        st.download_button("Download Excel", export_excel_bos(st.session_state.trx, SEKOLAH, pagu, total_keluar, sisa), file_name="Laporan-BOS-MTs-Muhammadiyah-Cilacap.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
        st.download_button("Download PDF - Untuk Dicetak & Tanda Tangan", export_pdf_bos(st.session_state.trx, SEKOLAH, pagu, total_keluar, sisa), file_name="Laporan-BOS-MTs-Muhammadiyah-Cilacap.pdf", mime="application/pdf", width="stretch")
    elif p=="Pengaturan":
        st.write(f"Nama: {SEKOLAH['nama']}"); st.write(f"NSM: {SEKOLAH['nsm']}"); st.write(f"NPSN: {SEKOLAH['npsn']}"); st.write(f"Alamat: {SEKOLAH['alamat']}"); st.write(f"Kepala: {SEKOLAH['kepala']}"); st.write(f"Bendahara: {SEKOLAH['bendahara']}")
        st.session_state.pagu=st.number_input("Pagu BOS Total", value=st.session_state.pagu, step=1000000)
        if st.button("HAPUS SEMUA DATA", width="stretch"):
            if supabase:
                try: supabase.table("bos_transaksi").delete().neq("id", -1).execute()
                except Exception: pass
            st.session_state.trx=[]; st.success("Data dihapus!")
