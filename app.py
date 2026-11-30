import json
import os
import uuid
from datetime import datetime
from html import escape

import streamlit as st

st.set_page_config(
    page_title="Kantin Smansaba",
    page_icon="🍃",
    layout="wide",
)

# -----------------------------
# DATA MENU
# -----------------------------
MENU = [
    {"id": 1, "name": "Mie Ayam", "price": 12000, "cat": "Makanan", "icon": "🍜"},
    {"id": 2, "name": "Mie Chili Oil", "price": 12000, "cat": "Makanan", "icon": "🍝"},
    {"id": 3, "name": "Tahu Walik", "price": 6000, "cat": "Camilan", "icon": "🥟"},
    {"id": 4, "name": "Air Putih", "price": 3000, "cat": "Minuman", "icon": "💧"},
    {"id": 5, "name": "Photachick", "price": 12000, "cat": "Makanan", "icon": "🍗"},
    {"id": 6, "name": "Kebab Daging", "price": 10000, "cat": "Makanan", "icon": "🌯"},
    {"id": 7, "name": "Burger", "price": 10000, "cat": "Makanan", "icon": "🍔"},
    {"id": 8, "name": "Es Teh Jumbo", "price": 5000, "cat": "Minuman", "icon": "🧋"},
    {"id": 9, "name": "Es Jeruk Jumbo", "price": 6000, "cat": "Minuman", "icon": "🍊"},
    {"id": 10, "name": "Nasi Ayam Bumbu Hitam", "price": 10000, "cat": "Makanan", "icon": "🍛"},
    {"id": 11, "name": "Chicken Katsu", "price": 12000, "cat": "Makanan", "icon": "🍱"},
    {"id": 12, "name": "Nasi Ayam Geprek", "price": 12000, "cat": "Makanan", "icon": "🍗"},
    {"id": 13, "name": "Susu Nobo Vanilla", "price": 3500, "cat": "Minuman", "icon": "🥛"},
    {"id": 14, "name": "Pisang Kembung", "price": 7000, "cat": "Camilan", "icon": "🍌"},
    {"id": 15, "name": "Roti Maryam", "price": 6000, "cat": "Camilan", "icon": "🫓"},
    {"id": 16, "name": "Risol Mayo", "price": 3500, "cat": "Camilan", "icon": "🥠"},
    {"id": 17, "name": "Kwetiaw", "price": 12000, "cat": "Makanan", "icon": "🍜"},
    {"id": 18, "name": "Jus Alpukat", "price": 6000, "cat": "Minuman", "icon": "🥑"},
    {"id": 19, "name": "Jus Strawberry", "price": 7000, "cat": "Minuman", "icon": "🍓"},
    {"id": 20, "name": "Jus Jambu", "price": 5000, "cat": "Minuman", "icon": "🍹"},
    {"id": 21, "name": "Teh Pucuk", "price": 3000, "cat": "Minuman", "icon": "🧃"},
    {"id": 22, "name": "Eskrim Paddlepop", "price": 4000, "cat": "Dessert", "icon": "🍦"},
    {"id": 23, "name": "Thai Tea", "price": 6000, "cat": "Minuman", "icon": "🧋"},
    {"id": 24, "name": "Green Tea", "price": 5000, "cat": "Minuman", "icon": "🍵"},
]

DATA_FILE = "kantin_smansaba_orders.json"


def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")


def load_history():
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []
    return []


def save_history(orders):
    # Simpan secara atomik agar file riwayat tidak mudah rusak jika proses terhenti.
    temp_file = DATA_FILE + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(orders, file, ensure_ascii=False, indent=2)
    os.replace(temp_file, DATA_FILE)


def calculate_totals(cart):
    subtotal = sum(MENU_BY_ID[item_id]["price"] * qty for item_id, qty in cart.items())
    count = sum(cart.values())
    if subtotal >= 50000:
        discount = round(subtotal * 0.10)
    elif subtotal >= 30000:
        discount = round(subtotal * 0.05)
    else:
        discount = 0
    return subtotal, discount, subtotal - discount, count


MENU_BY_ID = {item["id"]: item for item in MENU}


def create_order(customer, cart):
    subtotal, discount, total, _ = calculate_totals(cart)
    now = datetime.now()
    return {
        "id": "KS-" + now.strftime("%Y%m%d%H%M%S") + "-" + uuid.uuid4().hex[:4].upper(),
        "customer": customer.strip(),
        "date": now.isoformat(timespec="seconds"),
        "items": [
            {
                "name": MENU_BY_ID[item_id]["name"],
                "price": MENU_BY_ID[item_id]["price"],
                "qty": qty,
            }
            for item_id, qty in cart.items()
        ],
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
    }


# -----------------------------
# SESSION STATE
# -----------------------------
if "cart" not in st.session_state:
    st.session_state["cart"] = {}
if "history" not in st.session_state:
    st.session_state["history"] = load_history()
if "page" not in st.session_state:
    st.session_state["page"] = "Menu Kantin"
if "last_receipt" not in st.session_state:
    st.session_state["last_receipt"] = None
if "reset_customer_name" not in st.session_state:
    st.session_state["reset_customer_name"] = False
if st.session_state["reset_customer_name"]:
    st.session_state["customer_name_widget"] = ""
    st.session_state["reset_customer_name"] = False

# -----------------------------
# STYLE
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {background:#fffaf0;color:#20332b}
    .block-container {max-width:1200px;padding-top:1.5rem}
    .hero {background:linear-gradient(120deg,#145b45,#238763);color:white;
           padding:28px;border-radius:18px;margin-bottom:16px}
    .brand {font-weight:bold;font-size:24px}
    .brand span {color:#ffd39c}
    .hero h1 {font-size:clamp(27px,5vw,38px);margin:22px 0 8px}
    .hero p {line-height:1.6;margin-bottom:0}
    .menu-card {background:white;border-radius:18px;padding:15px;
                box-shadow:0 4px 15px #0001;min-height:185px;margin-bottom:10px}
    .food-icon {font-size:35px;background:#e8f5ee;width:65px;height:65px;
                border-radius:15px;display:grid;place-items:center}
    .menu-card h3 {font-size:15px;margin:10px 0}
    .desc {font-size:12px;color:#718078}
    .price {font-weight:bold;color:#176b50;font-size:14px}
    .discount-note {background:#fff5e8;padding:10px;border-radius:10px;
                    font-size:12px;color:#92551b}
    .small-muted {font-size:13px;color:#718078}
    footer {text-align:center;color:#718078;padding:20px}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="brand">🍃 Kantin <span>Smansaba</span></div>
      <h1>Lapar? Pilih favoritmu!</h1>
      <p>Pesan makanan dan minuman kantin dengan mudah.<br>
      Pilih menu, masukkan keranjang, dan lihat riwayat pesananmu.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# NAVIGATION
# -----------------------------
nav1, nav2 = st.columns(2)
with nav1:
    if st.button(
        "🛒 Menu Kantin",
        use_container_width=True,
        type="primary" if st.session_state["page"] == "Menu Kantin" else "secondary",
    ):
        st.session_state["page"] = "Menu Kantin"
        st.rerun()

with nav2:
    if st.button(
        "📋 Riwayat Pesanan",
        use_container_width=True,
        type="primary" if st.session_state["page"] == "Riwayat Pesanan" else "secondary",
    ):
        st.session_state["page"] = "Riwayat Pesanan"
        st.rerun()

st.divider()

# -----------------------------
# MENU PAGE
# -----------------------------
if st.session_state["page"] == "Menu Kantin":
    menu_col, cart_col = st.columns([2.2, 1], gap="large")

    with menu_col:
        query = st.text_input(
            "🔎 Cari menu favoritmu...",
            placeholder="Cari menu favoritmu...",
            key="menu_search",
        )
        categories = ["Semua", "Makanan", "Camilan", "Minuman", "Dessert"]
        selected_category = st.radio(
            "Kategori",
            categories,
            horizontal=True,
            label_visibility="collapsed",
            key="menu_category",
        )

        filtered = [
            item for item in MENU
            if (selected_category == "Semua" or item["cat"] == selected_category)
            and query.casefold() in item["name"].casefold()
        ]

        st.subheader("Menu Kantin")
        if not filtered:
            st.info("Menu tidak ditemukan.")
        else:
            cols = st.columns(3)
            for index, item in enumerate(filtered):
                with cols[index % 3]:
                    st.markdown(
                        f'<div class="menu-card">'
                        f'<div class="food-icon">{item["icon"]}</div>'
                        f'<h3>{escape(item["name"])}</h3>'
                        f'<div class="desc">{escape(item["cat"])}</div>'
                        f'<div class="price">{rupiah(item["price"])}</div></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        "+ Tambah",
                        key=f"add_{item['id']}",
                        use_container_width=True,
                    ):
                        cart = st.session_state["cart"]
                        cart[item["id"]] = cart.get(item["id"], 0) + 1
                        st.rerun()

    with cart_col:
        st.subheader("🛒 Pesananmu")
        cart = st.session_state["cart"]
        subtotal, discount, total, count = calculate_totals(cart)
        st.caption(f"{count} item")

        if not cart:
            st.markdown(
                '<div class="small-muted">Keranjang masih kosong ✨</div>',
                unsafe_allow_html=True,
            )
        else:
            for item_id in list(cart.keys()):
                item = MENU_BY_ID[item_id]
                qty = cart[item_id]
                left, right = st.columns([3, 1])
                with left:
                    st.markdown(f"**{escape(item['name'])}**")
                    st.caption(f"{rupiah(item['price'])} per item")
                with right:
                    st.markdown(f"**{rupiah(item['price'] * qty)}**")

                q1, q2, q3 = st.columns([1, 1, 1])
                with q1:
                    if st.button("−", key=f"minus_{item_id}"):
                        cart[item_id] -= 1
                        if cart[item_id] <= 0:
                            del cart[item_id]
                        st.rerun()
                with q2:
                    st.write(qty)
                with q3:
                    if st.button("+", key=f"plus_{item_id}"):
                        cart[item_id] += 1
                        st.rerun()
                st.divider()

        st.markdown(f"**Subtotal:** {rupiah(subtotal)}")
        st.markdown(f"**Diskon:** {'-' if discount else ''}{rupiah(discount)}")
        st.markdown(f"### Total: :green[{rupiah(total)}]")
        st.markdown(
            '<div class="discount-note">Diskon 5% untuk belanja minimal Rp30.000. '
            'Diskon 10% untuk belanja minimal Rp50.000.</div>',
            unsafe_allow_html=True,
        )

        # Penting: key widget berbeda dari variabel session-state yang diatur aplikasi.
        # Jangan mengubah st.session_state["customer_name_widget"] setelah text_input dibuat.
        customer = st.text_input(
            "Nama pemesan",
            placeholder="Masukkan nama",
            max_chars=60,
            key="customer_name_widget",
        )
        checkout = st.button(
            "BUAT PESANAN →",
            disabled=(count == 0),
            use_container_width=True,
            type="primary",
            key="checkout_button",
        )

        if checkout:
            if not customer.strip():
                st.warning("Isi nama pemesan terlebih dahulu!")
            elif not cart:
                st.warning("Keranjang masih kosong!")
            else:
                order = create_order(customer, cart)
                updated_history = [order] + st.session_state["history"]
                try:
                    save_history(updated_history)
                except OSError as error:
                    st.error(
                        "Pesanan gagal disimpan ke file. "
                        "Periksa penyimpanan aplikasi. "
                        f"Detail: {escape(str(error))}"
                    )
                else:
                    st.session_state["history"] = updated_history
                    st.session_state["last_receipt"] = order
                    st.session_state["cart"] = {}
                    # Hapus nilai widget dengan mengubah key setelah aksi checkout,
                    # sebelum rerun; Streamlit tidak boleh mengubah key widget
                    # setelah widget dibuat dalam rerun yang sama.
                    st.session_state["reset_customer_name"] = True
                    st.success("Pesanan berhasil dibuat!")
                    st.rerun()

    # Struk terakhir ditampilkan di bawah menu/keranjang.
    if st.session_state["last_receipt"]:
        order = st.session_state["last_receipt"]
        with st.expander("🧾 Struk pesanan terakhir", expanded=True):
            st.markdown("## 🍃 KANTIN SMANSABA")
            st.caption("Kantin sekolah • Pesanan praktis")
            st.markdown("**BUKTI PEMESANAN**")
            st.write(f"Nomor pesanan: {order['id']}")
            st.write(f"Nama pemesan: {order['customer']}")
            st.write(
                "Tanggal: "
                + datetime.fromisoformat(order["date"]).strftime("%d/%m/%Y %H:%M:%S")
            )
            for line in order["items"]:
                st.write(
                    f"{line['name']} × {line['qty']} — "
                    f"{rupiah(line['price'] * line['qty'])}"
                )
            st.write(f"Subtotal: {rupiah(order['subtotal'])}")
            st.write(f"Diskon: {rupiah(order['discount'])}")
            st.markdown(f"### TOTAL BAYAR: {rupiah(order['total'])}")
            st.write(
                "Terima kasih sudah memesan! "
                "Silakan tunjukkan struk ini kepada penjaga kantin."
            )
            receipt_text = (
                "KANTIN SMANSABA\nBUKTI PEMESANAN\n"
                f"Nomor: {order['id']}\nNama: {order['customer']}\n"
                f"Tanggal: {order['date']}\n\n"
                + "\n".join(
                    f"{line['name']} x{line['qty']} = "
                    f"{rupiah(line['price'] * line['qty'])}"
                    for line in order["items"]
                )
                + f"\nSubtotal: {rupiah(order['subtotal'])}"
                + f"\nDiskon: {rupiah(order['discount'])}"
                + f"\nTOTAL: {rupiah(order['total'])}"
            )
            st.download_button(
                "⬇️ Unduh Struk (.txt)",
                receipt_text,
                file_name=f"struk_{order['id']}.txt",
                mime="text/plain",
            )

# -----------------------------
# HISTORY PAGE
# -----------------------------
else:
    st.subheader("📋 Riwayat Pesanan")
    st.write("Lihat kembali semua pesanan yang pernah kamu buat.")
    history = st.session_state["history"]
    st.caption(f"{len(history)} pesanan")

    if not history:
        st.info("Belum ada riwayat pesanan. Pesanan yang kamu buat akan muncul di sini.")
    else:
        for order in history:
            with st.container(border=True):
                st.markdown(f"### 🧾 Pesanan {escape(str(order.get('id', '-')))}")
                st.markdown(f"**Nama:** {escape(str(order.get('customer', '-')))}")
                try:
                    date_text = datetime.fromisoformat(order["date"]).strftime(
                        "%d/%m/%Y %H:%M:%S"
                    )
                except (ValueError, TypeError, KeyError):
                    date_text = str(order.get("date", "-"))
                st.markdown(f"**Tanggal:** {escape(date_text)}")
                st.markdown("**Daftar Menu:**")
                for line in order.get("items", []):
                    name = escape(str(line.get("name", "-")))
                    qty = int(line.get("qty", 0))
                    price = int(line.get("price", 0))
                    st.write(f"{name} × {qty} — {rupiah(price * qty)}")
                st.divider()
                st.write(f"Subtotal: {rupiah(order.get('subtotal', 0))}")
                st.write(f"Diskon: {rupiah(order.get('discount', 0))}")
                st.markdown(f"### Total Pembayaran: {rupiah(order.get('total', 0))}")

st.markdown(
    "<footer>© 2026 Kantin Smansaba • Pesan kantin lebih menyenangkan 🌱</footer>",
    unsafe_allow_html=True,
)
