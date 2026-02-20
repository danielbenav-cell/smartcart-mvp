import streamlit as st
import pandas as pd

# ==========================================
# 1. מאגר הנתונים הסטטי
# ==========================================
products_db = pd.DataFrame({
    'product_key': ['חלב', 'ביצים', 'קולה', 'במבה', 'פסטה', 'טונה', 'שמן זית'],
    'display_name': ['חלב טרה 3% (1 ליטר)', '12 ביצים L', 'קוקה-קולה זירו (1.5 ל\')', 'במבה מותג פרטי (80 גרם)', 'פסטה מותג פרטי (500 גרם)', 'רביעיית טונה מותג פרטי', 'שמן זית מותג פרטי (750 מ"ל)'],
    'price_super_zol': [7.10, 13.90, 8.20, 2.90, 3.50, 19.90, 32.90],
    'price_premium': [7.23, 14.10, 8.90, 3.50, 4.20, 22.90, 34.90],
    'price_neighborhood': [7.23, 14.20, 9.50, 3.90, 4.90, 24.90, 39.90]
})

delivery_costs = {'price_super_zol': 35, 'price_premium': 30, 'price_neighborhood': 25}
store_names = {'price_super_zol': 'סופר-זול', 'price_premium': 'פרימיום-מרקט', 'price_neighborhood': 'שכונתי'}

# ==========================================
# 2. ניהול זיכרון ומעברי שלבים (Callbacks)
# ==========================================
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'found_items' not in st.session_state:
    st.session_state.found_items = []
if 'missing_items' not in st.session_state:
    st.session_state.missing_items = []
if 'location' not in st.session_state:
    st.session_state.location = ""

def reset_search():
    st.session_state.step = 1

def analyze_list(raw_text, loc):
    # הגנה: מוודא שהמשתמש הזין גם מיקום וגם רשימה לפני שממשיכים
    if not raw_text.strip() or not loc.strip():
        st.warning("אנא הזן גם מיקום וגם רשימת מוצרים כדי להתחיל.")
        return
        
    st.session_state.location = loc
    raw_items = [item.strip() for item in raw_text.replace('\n', ',').split(',') if item.strip()]
    found = []
    missing = []
    
    for item in raw_items:
        match = products_db[products_db['product_key'].str.contains(item, na=False)]
        if not match.empty:
            found.append(match.iloc[0])
        else:
            missing.append(item)
            
    st.session_state.found_items = found
    st.session_state.missing_items = missing
    st.session_state.step = 2

def go_to_step_3():
    st.session_state.step = 3

# ==========================================
# 3. עיצוב הממשק
# ==========================================
st.set_page_config(page_title="SmartCart AI", page_icon="🛒", layout="wide")

col_empty, col_main, col_settings = st.columns([1, 2, 1], gap="large")

# ------------------------------------------
# עמודה ימנית: הגדרות קנייה
# ------------------------------------------
with col_settings:
    st.subheader("⚙️ הגדרות קנייה")
    
    delivery_method = st.radio("איך תרצה לקבל את ההזמנה?", ["הגעה לסניף", "משלוח עד הבית"], on_change=reset_search)

    if delivery_method == "משלוח עד הבית":
        # שימוש ב-placeholder והשארת שדה ריק כברירת מחדל
        location_input = st.text_input("הזן כתובת למשלוח:", placeholder="לדוגמה: תל אביב", value="", on_change=reset_search)
    else:
        location_input = st.text_input("באיזו עיר אתה נמצא?", placeholder="לדוגמה: פתח תקווה", value="", on_change=reset_search)

# ------------------------------------------
# עמודה אמצעית: התוכן הראשי
# ------------------------------------------
with col_main:
    st.title("🛒 SmartCart AI")
    st.caption("סוכן הקניות החכם שלך - אב טיפוס")
    st.divider()

    # שלב 1: הזנת רשימה
    if st.session_state.step == 1:
        st.subheader("📝 מה ברשימה היום?")
        
        # שימוש ב-placeholder והשארת אזור הטקסט ריק כברירת מחדל
        user_list_raw = st.text_area("הקלד מוצרים (מופרדים בפסיק או שורה חדשה)", placeholder="לדוגמה: חלב, ביצים, במבה, פסטה", value="", height=120)

        st.button("🔍 נתח רשימה", type="primary", on_click=analyze_list, args=(user_list_raw, location_input))

    # שלב 2: אימות מול הלקוח
    elif st.session_state.step == 2:
        st.subheader("🤔 בוא נוודא שהבנתי נכון...")
        
        if st.session_state.missing_items:
            st.warning(f"⚠️ לא מצאתי במאגר את המוצרים הבאים: {', '.join(st.session_state.missing_items)}")

        if st.session_state.found_items:
            found_df = pd.DataFrame(st.session_state.found_items)
            st.info(f"הכנתי עבורך את הסל הזול ביותר למוצרים הבאים (עבור {st.session_state.location}):")
            
            for i, row in found_df.iterrows():
                st.write(f"- **{row['display_name']}**")
            
            st.write(" ")
            
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                st.button("✅ הרשימה מעולה, הצג מחירים!", type="primary", on_click=go_to_step_3)
            with btn_col2:
                st.button("❌ בטל וחזור לעריכה", on_click=reset_search)
        else:
            st.error("לא זיהיתי אף מוצר. בוא ננסה שוב עם מוצרים מהמאגר.")
            st.button("חזור", on_click=reset_search)

    # שלב 3: תוצאות ההשוואה
    elif st.session_state.step == 3:
        st.subheader("🏆 תוצאות ההשוואה")
        found_df = pd.DataFrame(st.session_state.found_items)
        
        results = []
        for store_col, store_name in store_names.items():
            cart_total = found_df[store_col].sum()
            shipping_fee = delivery_costs[store_col] if delivery_method == "משלוח עד הבית" else 0
            final_total = cart_total + shipping_fee
            
            results.append({
                "רשת": store_name,
                'מחיר מוצרים': f"{cart_total:.2f} ש״ח",
                'דמי משלוח': f"{shipping_fee:.2f} ש״ח",
                'סה"כ לתשלום': final_total
            })
        
        results_df = pd.DataFrame(results).sort_values(by='סה"כ לתשלום')
        cheapest_store = results_df.iloc[0]['רשת']
        cheapest_price = results_df.iloc[0]['סה"כ לתשלום']
        
        results_df['סה"כ לתשלום'] = results_df['סה"כ לתשלום'].apply(lambda x: f"{x:.2f} ש״ח")
        results_df = results_df[['רשת', 'מחיר מוצרים', 'דמי משלוח', 'סה"כ לתשלום']]
        
        st.dataframe(results_df, use_container_width=True, hide_index=True)
        
        st.balloons()
        st.success(f"הדיל המשתלם ביותר כרגע הוא ב**{cheapest_store}** במחיר כולל של **{cheapest_price:.2f} ש״ח**!")
        
        st.button("🔄 התחל חיפוש חדש", on_click=reset_search)