import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="BOS Mobile", page_icon="💰", layout="centered")

# --- KONEK SUPABASE ---
supabase = None
conn_ok = False
try:
    from supabase import create_client
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    supabase = create_client(url, key)
    # tes koneksi
    supabase.table("bos_settings").select("id").eq("id",1).execute()
    conn_ok = True
except Exception as e:
    conn_ok = False

# --- LOAD SETTINGS ---
default = {
    "pagu": 120000000,
    "nama_sekolah": "MTs Muhammadiyah Cilacap",
    "nsm": "121233010015",
    "npsn": "20363356",
    "alamat": "Jl. Slamet No.11, Cilacap",
    "kepala": "Siswoyo, S.Pd.I",
    "bendahara": "Tri Wahyuningsih, S.Pd",
    "keterangan": ""
}
if "settings" not in st.session_state:
    st.session_state.settings = default.copy()

if conn_ok:
    try:
        r = supabase.table("bos_settings").select("*").eq("id",1).execute()
        if r.data:
            st.session_state.settings.update(r.data[0])
    except: pass

S = st.session_state.settings

# --- LOAD NOTA ---
def load_nota():
    if conn_ok:
        try:
            r = supabase.table("bos_nota").select("*").order("tanggal", desc=True).execute()
            return pd.DataFrame(r.data or [])
        except: return pd.DataFrame(st.session_state.get("nota_local", []))
    return pd.DataFrame(st.session_state.get("nota_local", []))

if "nota_local" not in st.session_state:
    st.session_state.nota_local = []

# --- MENU ---
menu = st.sidebar.selectbox("Menu", ["Dashboard", "Tambah Nota", "Edit Pagu & Keterangan", "Export"])

if menu == "Edit Pagu & Keterangan":
    st.title("✏️ Edit Pagu & Keterangan")
    if not conn_ok:
        st.warning("Belum tersambung Supabase - Pakai data lokal. Edit akan tersimpan lokal dulu, nanti setelah Secrets diisi akan tersimpan ke Supabase.")
    else:
        st.success("Tersambung Supabase ✅")

    pagu = st.number_input("Pagu BOS (Rp)", min_value=0, value=int(S.get("pagu",120000000)), step=1000000, format="%d")
    nama = st.text_input("Nama Sekolah", S.get("nama_sekolah",""))
    nsm = st.text_input("NSM", S.get("nsm",""))
    npsn = st.text_input("NPSN", S.get("npsn",""))
    alamat = st.text_area("Alamat", S.get("alamat",""))
    kepala = st.text_input("Kepala Madrasah", S.get("kepala",""))
    bendahara = st.text_input("Bendahara", S.get("bendahara",""))
    keterangan = st.text_area("Keterangan / Catatan BOS", S.get("keterangan",""), placeholder="Contoh: Dana BOS Tahap 1 Tahun 2026 untuk ATK, dll")

    if st.button("💾 Simpan", type="primary", use_container_width=True):
        new = {"pagu": int(pagu), "nama_sekolah": nama, "nsm": nsm, "npsn": npsn, "alamat": alamat, "kepala": kepala, "bendahara": bendahara, "keterangan": keterangan}
        st.session_state.settings.update(new)
        if conn_ok:
            try:
                supabase.table("bos_settings").upsert({"id":1, **new}).execute()
                st.success("Tersimpan ke Supabase ✅")
            except Exception as e:
                st.error(f"Gagal simpan ke Supabase: {e}")
        else:
            st.success("Tersimpan lokal ✅ - Isi Secrets di Streamlit agar tersimpan ke Supabase")
        st.rerun()

elif menu == "Tambah Nota":
    st.title("➕ Tambah Nota")
    tgl = st.date_input("Tanggal", date.today())
    ket = st.text_input("Keterangan Nota", placeholder="Contoh: Beli ATK")
    jml = st.number_input("Jumlah (Rp)", min_value=0, step=10000)
    if st.button("Simpan Nota", type="primary", use_container_width=True):
        if conn_ok:
            supabase.table("bos_nota").insert({"tanggal": str(tgl), "keterangan": ket, "jumlah": int(jml)}).execute()
        else:
            st.session_state.nota_local.append({"tanggal": str(tgl), "keterangan": ket, "jumlah": int(jml)})
        st.success("Nota tersimpan ✅")
        st.rerun()

elif menu == "Export":
    st.title("📥 Export")
    df = load_nota()
    st.dataframe(df, use_container_width=True)
    if not df.empty:
        st.download_button("Download Excel (CSV)", df.to_csv(index=False), "bos.csv", use_container_width=True)

else: # Dashboard
    df = load_nota()
    total_keluar = int(df["jumlah"].sum()) if not df.empty and "jumlah" in df else 0
    total_nota = len(df)
    pagu = int(S.get("pagu",120000000))
    sisa = pagu - total_keluar

    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#0f2b2e,#0e5a4a);padding:24px;border-radius:20px;color:white">
    <h1 style="margin:0">BOS Mobile</h1>
    <p>{S.get("nama_sekolah")}</p>
    <p>NSM {S.get("nsm")} - NPSN {S.get("npsn")}</p>
    <p>{S.get("alamat")}</p>
    <p>Kepala: {S.get("kepala")} - Bendahara: {S.get("bendahara")}</p>
    </div>
    """, unsafe_allow_html=True)

    if conn_ok:
        st.success("Tersambung Supabase ✅")
    else:
        st.warning("Belum tersambung Supabase - Pakai data lokal")

    if S.get("keterangan"):
        st.info(f"📌 Keterangan: {S.get('keterangan')}")

    c1,c2 = st.columns(2)
    c1.metric("Total Nota", f"{total_nota} Nota")
    c2.metric("Total Keluar", f"Rp {total_keluar:,}".replace(",","."))
    c3,c4 = st.columns(2)
    c3.metric("Pagu BOS", f"Rp {pagu:,}".replace(",","."))
    c4.metric("Sisa Dana", f"Rp {sisa:,}".replace(",","."))
    st.subheader("Daftar Nota Terakhir")
    st.dataframe(df.head(20), use_container_width=True)
    if st.button("✏️ Edit Pagu & Keterangan"):
        st.session_state["go_edit"] = True
