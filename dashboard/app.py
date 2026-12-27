import streamlit as st

import filter_grafik as fg

st.set_page_config(page_title="GIKnowledge Building 2025", page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="auto")

HALAMAN = [
    st.Page("halaman/pendaftar.py", title="Pendaftar", icon=":material/person_add:", default=True),
    st.Page("halaman/peserta.py", title="Peserta", icon=":material/groups:"),
]
halaman = st.navigation(HALAMAN, position="hidden")

st.html("""<style>
[data-testid="stMainBlockContainer"] {padding:0; max-width:none;}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {gap:0;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:6px;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#D8E8FB; opacity:1; font-size:13px; line-height:18px;}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {min-height:20px; margin-bottom:0;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {opacity:1;}
[data-testid="stSidebarUserContent"] {padding:14px 16px 8px;}
[data-testid="stSidebarContent"] {scrollbar-gutter:auto; scrollbar-width:thin; padding:0;}
.st-key-privasi {padding:24px;}
.st-key-merek p {font-size:18px; line-height:24px; font-weight:600; max-width:150px;}
.st-key-halaman {background:#0F447C; border-radius:12px; padding:8px; gap:8px !important; margin-bottom:4px;}
.st-key-halaman_aktif, .st-key-halaman_lain {min-height:40px;}
.st-key-halaman p {font-size:13px;}
.st-key-halaman a {border:1px solid #8DB8E8; border-radius:8px; padding:8px 12px; height:40px; margin:0; background:transparent;}
.st-key-halaman a:hover {background:#1B5A9C;}
.st-key-halaman a p, .st-key-halaman a span {font-size:15px; font-weight:500; color:#fff;}
.st-key-halaman_aktif a, .st-key-halaman_aktif a:hover {background:#fff; border-color:#fff;}
.st-key-halaman_aktif a p, .st-key-halaman_aktif a span {color:#0A3C71; font-weight:600;}
@media (max-width:768px) {[data-testid="stMainBlockContainer"] {padding-top:56px;}}
@media (min-width:769px) {
  header[data-testid="stHeader"], [data-testid="stSidebarHeader"] {display:none;}
  [data-testid="stSidebar"] {width:232px !important; min-width:232px !important; transform:none !important;}
}
</style>""")

fg.ingat_filter()
with st.sidebar:
    with st.container(key="merek"):
        st.markdown("GIKnowledge Building 2025")
    with st.container(key="halaman"):
        st.markdown("Pilih halaman")
        for p in HALAMAN:
            with st.container(key="halaman_aktif" if p.title == halaman.title else "halaman_lain"):
                st.page_link(p, width="stretch")

halaman.run()
