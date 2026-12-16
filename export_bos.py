import io
def export_excel_bos(trx_list, sekolah, pagu, total_keluar, sisa):
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = 'Laporan BOS ERKAM'
    ws.merge_cells('A1:H1'); ws['A1'] = f"LAPORAN BOS - {sekolah['nama']}"; ws['A1'].font = Font(bold=True, size=14)
    ws.merge_cells('A2:H2'); ws['A2'] = f"NSM {sekolah.get('nsm','121233010015')} - NPSN {sekolah.get('npsn','20363356')} - {sekolah['alamat']}"; ws['A2'].font = Font(size=11)
    ws.merge_cells('A3:H3'); ws['A3'] = f"Kepala: {sekolah['kepala']} - Bendahara: {sekolah['bendahara']} - Tahun {sekolah['tahun']} - ERKAM Kemenag"; ws['A3'].font = Font(size=11)
    ws.merge_cells('A4:H4'); ws['A4'] = f"Pagu Rp {pagu:,} - Total Keluar Rp {total_keluar:,} - Sisa Rp {sisa:,}"; ws['A4'].font = Font(bold=True, size=11)
    header = ['No Nota','Tanggal','Toko','Keterangan','Kategori','Sumber Dana','Nominal','Status']
    for c, h in enumerate(header, 1):
        cell = ws.cell(row=6, column=c, value=h); cell.font = Font(bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='0B2C4A'); cell.alignment = Alignment(horizontal='center')
    for r, tr in enumerate(trx_list, 7):
        ws.cell(row=r, column=1, value=tr['no_nota']); ws.cell(row=r, column=2, value=tr['tgl']); ws.cell(row=r, column=3, value=tr['toko']); ws.cell(row=r, column=4, value=tr['ket']); ws.cell(row=r, column=5, value=tr['kategori']); ws.cell(row=r, column=6, value=tr['sumber']); ws.cell(row=r, column=7, value=tr['nominal']); ws.cell(row=r, column=8, value='Sudah Diverifikasi')
    ws.cell(row=7+len(trx_list), column=6, value='TOTAL').font = Font(bold=True)
    ws.cell(row=7+len(trx_list), column=7, value=total_keluar).font = Font(bold=True)
    for col in ['A','B','C','D','E','F','G','H']: ws.column_dimensions[col].width = 22
    ws.column_dimensions['D'].width = 40
    buf = io.BytesIO(); wb.save(buf); buf.seek(0); return buf.getvalue()
def export_pdf_bos(trx_list, sekolah, pagu, total_keluar, sisa):
    from fpdf import FPDF
    pdf = FPDF('L', 'mm', 'A4'); pdf.add_page(); pdf.set_auto_page_break(True, 15)
    pdf.set_font('Helvetica', 'B', 14); pdf.cell(0, 8, f"LAPORAN BOS - {sekolah['nama']}", new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.set_font('Helvetica', '', 10); pdf.cell(0, 6, f"NSM {sekolah.get('nsm','121233010015')} | NPSN {sekolah.get('npsn','20363356')} | {sekolah['alamat']}", new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.cell(0, 6, f"Kepala: {sekolah['kepala']} | Bendahara: {sekolah['bendahara']} | Tahun {sekolah['tahun']} | ERKAM Kemenag", new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.cell(0, 6, f"Pagu Rp {pagu:,} | Total Keluar Rp {total_keluar:,} | Sisa Rp {sisa:,}", new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.ln(3)
    pdf.set_font('Helvetica', 'B', 9); pdf.set_fill_color(11, 44, 74); pdf.set_text_color(255,255,255)
    for w, h in [('No Nota',28),('Tanggal',24),('Toko',45),('Keterangan',65),('Kategori',30),('Sumber',28),('Nominal',35)]:
        pdf.cell(w, 8, h, border=1, fill=True, align='C')
    pdf.ln(); pdf.set_text_color(0,0,0); pdf.set_font('Helvetica', '', 8)
    for tr in trx_list:
        pdf.cell(28, 7, tr['no_nota'], border=1); pdf.cell(24, 7, tr['tgl'], border=1); pdf.cell(45, 7, tr['toko'][:25], border=1); pdf.cell(65, 7, tr['ket'][:45], border=1); pdf.cell(30, 7, tr['kategori'][:18], border=1); pdf.cell(28, 7, tr['sumber'][:16], border=1); pdf.cell(35, 7, f"Rp {tr['nominal']:,}", border=1, align='R'); pdf.ln()
    pdf.set_font('Helvetica', 'B', 10); pdf.cell(220, 8, 'TOTAL', border=1, align='R'); pdf.cell(35, 8, f"Rp {total_keluar:,}", border=1, align='R'); pdf.ln(14)
    pdf.set_font('Helvetica', '', 10); pdf.cell(130, 6, 'Mengetahui,'); pdf.cell(0, 6, 'Cilacap, ....................', new_x='LMARGIN', new_y='NEXT')
    pdf.cell(130, 6, 'Kepala MTs Muhammadiyah Cilacap'); pdf.cell(0, 6, 'Bendahara BOS', new_x='LMARGIN', new_y='NEXT'); pdf.ln(12)
    pdf.set_font('Helvetica', 'B', 10); pdf.cell(130, 6, sekolah['kepala']); pdf.cell(0, 6, sekolah['bendahara'], new_x='LMARGIN', new_y='NEXT')
    return bytes(pdf.output())
