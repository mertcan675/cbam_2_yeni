import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import fonts
from reportlab.lib.units import inch
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

# =====================================================
# CBAM PARAMETRELERİ
# =====================================================

SEKTOR_KATSAYI = {
    "Çimento": 0.82,
    "Demir-Çelik": 2.10,
    "Alüminyum": 1.60,
    "Gübre": 1.50
}

YAKIT_KATSAYI = {
    "Doğalgaz": 1.00,
    "Kömür": 1.25,
    "Elektrik": 0.45
}

KARBON_FIYAT = 80  # EUR / tCO2

# =====================================================
# STREAMLIT AYARI
# =====================================================

st.set_page_config(page_title="CBAM Raporlama Sistemi", layout="centered")

st.title("CBAM Emisyon ve Maliyet Hesaplama Aracı")
st.caption("Hesaplamalar AB 2023/956 sayılı yönetmelik baz alınarak hazırlanmıştır.")

st.header("1. Şirket Bilgileri")

sirket = st.text_input("Şirket Adı")
email = st.text_input("E-posta")
telefon = st.text_input("Telefon")
sehir = st.text_input("Şehir")

st.header("2. Üretim ve Emisyon Bilgileri")

sektor = st.selectbox("Sektör", list(SEKTOR_KATSAYI.keys()))
yakit = st.selectbox("Kullanılan Yakıt Türü", list(YAKIT_KATSAYI.keys()))
miktar = st.number_input("Yıllık Üretim Miktarı (ton)", min_value=0.0)

if st.button("CBAM Hesapla ve PDF Oluştur"):

    sektor_k = SEKTOR_KATSAYI[sektor]
    yakit_k = YAKIT_KATSAYI[yakit]

    gomulu_emisyon = miktar * sektor_k * yakit_k
    cbam_maliyet = gomulu_emisyon * KARBON_FIYAT
    cbam_2034 = cbam_maliyet

    st.success(f"Gömülü Emisyon: {gomulu_emisyon:,.2f} tCO₂")
    st.success(f"Tahmini CBAM Maliyeti: {cbam_maliyet:,.2f} EUR")
    st.warning(f"2034 Projeksiyon Maliyeti: {cbam_2034:,.2f} EUR")

    grafik_df = pd.DataFrame({
        "Dönem": ["Mevcut", "2034"],
        "CBAM Maliyeti (EUR)": [cbam_maliyet, cbam_2034]
    })

    st.bar_chart(grafik_df.set_index("Dönem"))

    # =====================================================
    # PROFESYONEL PDF (REPORTLAB)
    # =====================================================

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)

    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>CBAM RAPORU</b>", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(
        "Hesaplamalar AB 2023/956 sayılı yönetmelik baz alınarak hazırlanmıştır.",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("<b>1. Şirket Bilgileri</b>", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))

    sirket_tablosu = Table([
        ["Şirket Adı", sirket],
        ["Şehir", sehir],
        ["E-posta", email],
        ["Telefon", telefon],
    ])

    sirket_tablosu.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))

    elements.append(sirket_tablosu)
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("<b>2. Hesaplama Sonuçları</b>", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))

    sonuc_tablosu = Table([
        ["Sektör", sektor],
        ["Yakıt Türü", yakit],
        ["Üretim (ton)", f"{miktar:,.2f}"],
        ["Gömülü Emisyon (tCO₂)", f"{gomulu_emisyon:,.2f}"],
        ["CBAM Maliyeti (EUR)", f"{cbam_maliyet:,.2f}"],
        ["2034 Projeksiyonu (EUR)", f"{cbam_2034:,.2f}"]
    ])

    sonuc_tablosu.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke)
    ]))

    elements.append(sonuc_tablosu)
    elements.append(Spacer(1, 0.5 * inch))

    elements.append(Paragraph(
        "<b>Sorumluluk Reddi:</b> Bu rapor bilgilendirme amaçlıdır. "
        "Nihai CBAM yükümlülükleri doğrulanmış resmi emisyon verilerine göre değişebilir.",
        styles["Normal"]
    ))

    doc.build(elements)

    buffer.seek(0)

    st.download_button(
        label="PDF Raporunu İndir",
        data=buffer,
        file_name=f"CBAM_Rapor_{datetime.now().year}.pdf",
        mime="application/pdf"
    )
