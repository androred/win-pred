import sys
import os

import streamlit as st
import pandas as pd
import pickle
import matplotlib.pyplot as plt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from style import base_css, style_fig, GOOD, NEUTRAL, CRITICAL, INK_PRIMARY

st.markdown(base_css(), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Load model
# ---------------------------------------------------------------------------
@st.cache_resource
def load_model():
    with open("models/model.pkl", "rb") as f:
        return pickle.load(f)

payload = load_model()
model = payload["model"]
model_name = payload["model_name"]
features = payload["features"]
win_rate_dict = payload["win_rate_dict"]
label_map = payload["label_map"]
accuracy = payload["accuracy"]

teams = sorted(win_rate_dict.keys())

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="page-header">
        <h1>Prediksi Hasil</h1>
        <p>Pilih dua tim dan lihat prediksi hasil pertandingan berbasis data historis World Cup</p>
        <div class="meta">Model: {model_name} &nbsp;·&nbsp; Akurasi: {accuracy*100:.1f}%</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Cara menggunakan", expanded=False):
    st.markdown(
        """
        1. Pilih **Tim A** dan **Tim B** yang ingin dipertandingkan.
        2. Atur apakah pertandingan dimainkan di **lapangan netral** atau **kandang Tim A**.
        3. Klik tombol **Prediksi Hasil**.
        4. Lihat hasil prediksi, win rate kedua tim, dan probabilitas tiap kemungkinan hasil.
        """
    )
    st.caption(
        "Model memprediksi berdasarkan **win rate historis** tiap tim di FIFA World Cup — "
        "bukan berdasarkan pemain, pelatih, atau kondisi tim saat ini."
    )

st.write("")

# ---------------------------------------------------------------------------
# Input — pemilihan tim
# ---------------------------------------------------------------------------
col1, col_vs, col2 = st.columns([5, 1, 5])

with col1:
    st.markdown("**Tim A (Home)**")
    tim_a = st.selectbox(
        "Tim A", teams,
        index=teams.index("Brazil") if "Brazil" in teams else 0,
        label_visibility="collapsed",
    )

with col_vs:
    st.markdown(
        f"<div style='text-align:center; padding-top:0.4rem; font-weight:700; color:{INK_PRIMARY};'>VS</div>",
        unsafe_allow_html=True,
    )

with col2:
    st.markdown("**Tim B (Away)**")
    default_b = "Germany" if "Germany" in teams else teams[1]
    tim_b = st.selectbox(
        "Tim B", teams,
        index=teams.index(default_b),
        label_visibility="collapsed",
    )

st.write("")
lapangan_netral = st.toggle(
    "Lapangan netral (bukan kandang salah satu tim)",
    value=True,
    help="ON = pertandingan di negara ketiga. OFF = dianggap dimainkan di kandang Tim A.",
)

st.write("")
btn_col1, btn_col2, btn_col3 = st.columns([1, 1.2, 1])
with btn_col2:
    prediksi_clicked = st.button("Prediksi Hasil", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Hasil Prediksi
# ---------------------------------------------------------------------------
if prediksi_clicked:
    if tim_a == tim_b:
        st.warning("Pilih dua tim yang berbeda.")
    else:
        wr_a = win_rate_dict.get(tim_a, 0.33)
        wr_b = win_rate_dict.get(tim_b, 0.33)
        diff = wr_a - wr_b
        netral = 1 if lapangan_netral else 0

        fitur = pd.DataFrame([[wr_a, wr_b, diff, netral]], columns=features)
        hasil = model.predict(fitur)[0]
        proba = model.predict_proba(fitur)[0]
        kelas = model.classes_

        banner_class = {"W": "result-win", "D": "result-draw", "L": "result-lose"}[hasil]
        banner_text = {
            "W": f"{tim_a} diprediksi menang",
            "D": "Pertandingan diprediksi seri",
            "L": f"{tim_b} diprediksi menang",
        }[hasil]

        st.markdown(
            f'<div class="result-banner {banner_class}">{banner_text}</div>',
            unsafe_allow_html=True,
        )

        selisih_persen = abs(diff) * 100
        if hasil == "W":
            alasan = (
                f"<b>{tim_a}</b> punya win rate historis <b>{wr_a*100:.1f}%</b>, "
                f"lebih tinggi {selisih_persen:.1f} poin dibanding <b>{tim_b}</b> ({wr_b*100:.1f}%). "
                f"Tim dengan riwayat kemenangan lebih banyak di World Cup cenderung diprediksi menang lagi."
            )
        elif hasil == "L":
            alasan = (
                f"<b>{tim_b}</b> punya win rate historis <b>{wr_b*100:.1f}%</b>, "
                f"lebih tinggi {selisih_persen:.1f} poin dibanding <b>{tim_a}</b> ({wr_a*100:.1f}%). "
                f"Tim dengan riwayat kemenangan lebih banyak di World Cup cenderung diprediksi menang."
            )
        else:
            alasan = (
                f"Win rate kedua tim cukup berimbang — <b>{tim_a}</b> {wr_a*100:.1f}% vs "
                f"<b>{tim_b}</b> {wr_b*100:.1f}% (selisih hanya {selisih_persen:.1f} poin). "
                f"Karena kekuatan historisnya mirip, model memprediksi hasil seri."
            )
        if netral == 0:
            alasan += f" Faktor tambahan: <b>{tim_a}</b> bermain di kandang sendiri, memberi sedikit keuntungan ekstra."

        st.markdown(f'<div class="card"><p>{alasan}</p></div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric(f"Win rate {tim_a}", f"{wr_a*100:.1f}%")
        with col2:
            st.metric(f"Win rate {tim_b}", f"{wr_b*100:.1f}%")

        st.markdown('<div class="section-title">Probabilitas setiap hasil</div>', unsafe_allow_html=True)

        urut = sorted(zip(kelas, proba), key=lambda x: -x[1])
        label_tampil = {
            "W": f"{tim_a} menang",
            "D": "Seri",
            "L": f"{tim_b} menang",
        }

        for k, p in urut:
            st.write(f"**{label_tampil[k]}** — {p*100:.1f}%")
            st.progress(float(p))

        fig, ax = plt.subplots(figsize=(7, 3.5))
        labels_chart = [label_tampil[k] for k, _ in urut]
        values_chart = [p * 100 for _, p in urut]
        bar_colors = {"W": GOOD, "D": NEUTRAL, "L": CRITICAL}
        colors_chart = [bar_colors[k] for k, _ in urut]

        bars = ax.bar(labels_chart, values_chart, color=colors_chart, width=0.55)
        for bar, val in zip(bars, values_chart):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                     f"{val:.1f}%", ha="center", fontweight="bold", color=INK_PRIMARY)
        ax.set_ylabel("Probabilitas (%)")
        ax.set_ylim(0, 100)
        ax.set_title(f"{tim_a} vs {tim_b}")
        style_fig(fig, ax)
        fig.tight_layout()
        st.pyplot(fig)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="footer-note">
        Model dilatih dari data historis FIFA World Cup (1930–2022).
        Prediksi hanya berdasarkan win rate historis — tidak memperhitungkan pemain, pelatih, atau kondisi terkini.
    </div>
    """,
    unsafe_allow_html=True,
)
