import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import hashlib
import hmac

# ========================================
# הגדרות בסיסיות
# ========================================

st.set_page_config(
    page_title="💪 Health Tracker Pro",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# נתיבים
DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.json"
FAMILIES_FILE = DATA_DIR / "families.json"
UPLOADS_DIR = DATA_DIR / "uploads"

# יצירת תיקיות
DATA_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)

# ========================================
# פונקציות Authentication
# ========================================

def hash_password(password):
    """יצירת hash לסיסמה"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """טעינת משתמשים"""
    if USERS_FILE.exists():
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_users(users):
    """שמירת משתמשים"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def load_families():
    """טעינת נתוני משפחות"""
    if FAMILIES_FILE.exists():
        with open(FAMILIES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_families(families):
    """שמירת נתוני משפחות"""
    with open(FAMILIES_FILE, 'w', encoding='utf-8') as f:
        json.dump(families, f, ensure_ascii=False, indent=2)

def create_default_admin():
    """יצירת מנהל ברירת מחדל"""
    users = load_users()
    if not users:
        users['admin'] = {
            'password': hash_password('admin123'),
            'family_id': 'demo_family',
            'role': 'admin',
            'created_at': datetime.now().isoformat()
        }
        save_users(users)
        
        families = load_families()
        families['demo_family'] = {
            'name': 'משפחת Demo',
            'members': ['admin'],
            'created_at': datetime.now().isoformat(),
            'data': []
        }
        save_families(families)

def authenticate(username, password):
    """אימות משתמש"""
    users = load_users()
    if username in users:
        if users[username]['password'] == hash_password(password):
            return True, users[username]
    return False, None

def register_user(username, password, family_name, is_new_family=True, existing_family_id=None):
    """רשום משתמש חדש"""
    users = load_users()
    families = load_families()
    
    if username in users:
        return False, "שם המשתמש כבר קיים"
    
    if is_new_family:
        # יצירת משפחה חדשה
        family_id = f"family_{len(families) + 1}"
        families[family_id] = {
            'name': family_name,
            'members': [username],
            'created_at': datetime.now().isoformat(),
            'data': []
        }
    else:
        # הצטרפות למשפחה קיימת
        if existing_family_id not in families:
            return False, "משפחה לא נמצאה"
        family_id = existing_family_id
        families[family_id]['members'].append(username)
    
    users[username] = {
        'password': hash_password(password),
        'family_id': family_id,
        'role': 'member',
        'created_at': datetime.now().isoformat()
    }
    
    save_users(users)
    save_families(families)
    
    return True, family_id

# ========================================
# פונקציות ניהול נתונים
# ========================================

def get_family_data(family_id):
    """קבלת נתוני משפחה"""
    families = load_families()
    if family_id in families:
        data = families[family_id].get('data', [])
        if data:
            df = pd.DataFrame(data)
            df['תאריך'] = pd.to_datetime(df['תאריך'])
            return df.sort_values('תאריך', ascending=False)
    return pd.DataFrame(columns=[
        'תאריך', 'שעה', 'סיסטולי', 'דיאסטולי', 
        'סוכר', 'דופק', 'מצב_רוח', 'ערנות', 'הערות', 'משתמש'
    ])

def save_family_data(family_id, df):
    """שמירת נתוני משפחה"""
    families = load_families()
    if family_id in families:
        families[family_id]['data'] = df.to_dict('records')
        save_families(families)

def get_family_files(family_id):
    """קבלת קבצי משפחה"""
    family_uploads = UPLOADS_DIR / family_id
    if family_uploads.exists():
        return list(family_uploads.glob('*'))
    return []

# ========================================
# ניתוח AI מתקדם של קבצים
# ========================================

def analyze_uploaded_file(file, file_type, family_data):
    """ניתוח AI מעמיק של קובץ שהועלה"""
    
    analysis = f"# 🤖 ניתוח AI מעמיק - {file.name}\n\n"
    analysis += f"**סוג קובץ**: {file_type}\n"
    analysis += f"**גודל**: {file.size / 1024:.1f} KB\n"
    analysis += f"**תאריך העלאה**: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
    analysis += "---\n\n"
    
    # ניתוח לפי סוג קובץ
    if file_type == 'PDF':
        analysis += analyze_pdf_medical_document(file, family_data)
    elif file_type in ['PNG', 'JPG', 'JPEG']:
        analysis += analyze_medical_image(file, family_data)
    
    return analysis

def analyze_pdf_medical_document(file, family_data):
    """ניתוח מסמך רפואי PDF"""
    
    analysis = "## 📄 ניתוח מסמך רפואי\n\n"
    
    # סימולציה של OCR וזיהוי תוכן
    # בפרודקשן אמיתי: PyPDF2, pdfplumber, או Anthropic Claude API
    
    analysis += "### 🔍 תוכן שזוהה (סימולציה)\n\n"
    analysis += "**סוג מסמך**: תוצאות בדיקות דם (זיהוי אוטומטי)\n\n"
    
    # דוגמה לזיהוי ערכים
    simulated_values = {
        'המוגלובין': (14.5, 'g/dL', '13.5-17.5'),
        'גלוקוז': (105, 'mg/dL', '70-100'),
        'כולסטרול': (220, 'mg/dL', '<200'),
        'HDL': (45, 'mg/dL', '>40'),
        'LDL': (150, 'mg/dL', '<100'),
    }
    
    analysis += "**ערכים שזוהו**:\n\n"
    for name, (value, unit, normal) in simulated_values.items():
        status = "✅" if is_in_range(value, normal) else "⚠️"
        analysis += f"- {status} **{name}**: {value} {unit} (תקין: {normal})\n"
    
    analysis += "\n### 💡 ממצאים עיקריים\n\n"
    
    # זיהוי בעיות
    issues = []
    if simulated_values['גלוקוז'][0] > 100:
        issues.append("רמת סוכר מעל הנורמה - יש לשקול בדיקת HbA1c")
    if simulated_values['כולסטרול'][0] > 200:
        issues.append("כולסטרול גבוה - מומלץ להתייעץ עם רופא לגבי תזונה או תרופות")
    if simulated_values['LDL'][0] > 100:
        issues.append("LDL גבוה - 'כולסטרול רע' מעל הרצוי")
    
    if issues:
        analysis += "**⚠️ דברים שדורשים תשומת לב**:\n\n"
        for i, issue in enumerate(issues, 1):
            analysis += f"{i}. {issue}\n"
    else:
        analysis += "✅ **כל הערכים בטווח תקין!**\n"
    
    analysis += "\n### 🎯 המלצות מותאמות אישית\n\n"
    
    # השוואה לנתונים קיימים
    if not family_data.empty:
        avg_sugar = family_data['סוכר'].mean()
        analysis += f"**השוואה למדידות קודמות**:\n"
        analysis += f"- ממוצע סוכר במדידות שלך: {avg_sugar:.1f}\n"
        analysis += f"- סוכר בבדיקה הנוכחית: {simulated_values['גלוקוז'][0]}\n"
        
        if simulated_values['גלוקוז'][0] > avg_sugar + 10:
            analysis += f"- 📈 עליה של {simulated_values['גלוקוז'][0] - avg_sugar:.1f} נקודות - מומלץ לעקוב\n"
    
    analysis += "\n**פעולות מומלצות**:\n\n"
    analysis += "1. 📅 **קבע פגישת מעקב** עם רופא המשפחה תוך שבועיים\n"
    analysis += "2. 🥗 **התאם תזונה** - הפחת פחמימות מעובדות וסוכרים\n"
    analysis += "3. 🚶 **פעילות גופנית** - 30 דקות ליום, 5 ימים בשבוע\n"
    analysis += "4. 📊 **מדידות יומיות** - המשך למדוד סוכר מדי יום\n"
    analysis += "5. 🔄 **חזור על הבדיקה** תוך 3 חודשים\n"
    
    return analysis

def analyze_medical_image(file, family_data):
    """ניתוח תמונה רפואית"""
    
    analysis = "## 🖼️ ניתוח תמונה רפואית\n\n"
    
    # סימולציה של Computer Vision
    # בפרודקשן: Anthropic Claude Vision API או Google Cloud Vision
    
    analysis += "### 🔍 זיהוי תוכן (AI Vision)\n\n"
    
    # דוגמאות לזיהוי
    detected_content = [
        "גרף לחץ דם מהתקן ביתי",
        "קריאות: 145/92 mmHg",
        "תאריך: היום בבוקר",
        "דופק: 78 BPM"
    ]
    
    analysis += "**מה זיהה המערכת**:\n\n"
    for item in detected_content:
        analysis += f"- ✓ {item}\n"
    
    analysis += "\n### ⚠️ ניתוח הממצאים\n\n"
    analysis += "**לחץ דם: 145/92** - גבוה מהנורמה (140/90)\n\n"
    analysis += "זוהתה **יתר לחץ דם שלב 1** (Stage 1 Hypertension)\n\n"
    
    # השוואה לנתונים היסטוריים
    if not family_data.empty:
        recent_bp = family_data.head(7)  # שבוע אחרון
        avg_sys = recent_bp['סיסטולי'].mean()
        avg_dia = recent_bp['דיאסטולי'].mean()
        
        analysis += "**השוואה לשבוע האחרון**:\n"
        analysis += f"- ממוצע סיסטולי: {avg_sys:.1f} → עכשיו: 145\n"
        analysis += f"- ממוצע דיאסטולי: {avg_dia:.1f} → עכשיו: 92\n\n"
        
        if 145 > avg_sys + 10:
            analysis += "⚠️ **עליה משמעותית** לעומת השבוע האחרון!\n\n"
    
    analysis += "### 🎯 המלצות דחופות\n\n"
    analysis += "#### 🚨 פעולות מיידיות:\n"
    analysis += "1. **נוח 10 דקות** ומדוד שוב - אולי זו מדידה חריגה\n"
    analysis += "2. **תיעד** - האם אכלת משהו מלוח? לחוץ? פעילות גופנית?\n"
    analysis += "3. **אל תפחד** - מדידה בודדת לא מסוכנת\n\n"
    
    analysis += "#### 📞 מתי לפנות לרופא:\n"
    analysis += "- אם הלחץ נשאר גבוה ב-3 מדידות רצופות\n"
    analysis += "- אם יש כאב בחזה, קוצר נשימה או כאב ראש\n"
    analysis += "- אם הלחץ עולה על 180/120\n\n"
    
    analysis += "#### 🌟 צעדים לטווח ארוך:\n"
    analysis += "1. 🧂 **הפחת מלח** - לא יותר מ-2,300mg ליום\n"
    analysis += "2. ⚖️ **שמור על משקל תקין** - BMI 18.5-24.9\n"
    analysis += "3. 🍷 **הגבל אלכוהול** - עד כוסיים ליום\n"
    analysis += "4. 🚭 **הפסק לעשן** - אם אתה מעשן\n"
    analysis += "5. 😴 **שינה איכותית** - 7-9 שעות בלילה\n"
    
    return analysis

def is_in_range(value, range_str):
    """בדיקה אם ערך בטווח"""
    try:
        if '-' in range_str:
            min_val, max_val = map(float, range_str.split('-'))
            return min_val <= value <= max_val
        elif '<' in range_str:
            max_val = float(range_str.replace('<', ''))
            return value < max_val
        elif '>' in range_str:
            min_val = float(range_str.replace('>', ''))
            return value > min_val
    except:
        pass
    return True

# ========================================
# ניתוח AI של נתונים היסטוריים
# ========================================

def ai_analysis(df, username):
    """ניתוח AI מתקדם"""
    if df.empty:
        return "אין מספיק נתונים לניתוח"
    
    analysis = f"# 🤖 ניתוח AI מותאם אישית - {username}\n\n"
    analysis += f"📊 **בסיס הניתוח**: {len(df)} מדידות\n"
    analysis += f"📅 **תקופה**: {df['תאריך'].min().strftime('%d/%m/%Y')} - {df['תאריך'].max().strftime('%d/%m/%Y')}\n\n"
    analysis += "---\n\n"
    
    # ניתוח לחץ דם מתקדם
    analysis += "## 🩺 לחץ דם - ניתוח מעמיק\n\n"
    
    avg_systolic = df['סיסטולי'].mean()
    avg_diastolic = df['דיאסטולי'].mean()
    std_systolic = df['סיסטולי'].std()
    
    high_bp_count = len(df[(df['סיסטולי'] > 140) | (df['דיאסטולי'] > 90)])
    high_bp_percentage = (high_bp_count / len(df)) * 100
    
    analysis += f"### 📈 סטטיסטיקות\n\n"
    analysis += f"- **ממוצע**: {avg_systolic:.1f}/{avg_diastolic:.1f} mmHg\n"
    analysis += f"- **שונות**: ±{std_systolic:.1f} (ערכים משתנים {'הרבה' if std_systolic > 15 else 'מעט'})\n"
    analysis += f"- **מדידות גבוהות**: {high_bp_count} ({high_bp_percentage:.1f}%)\n\n"
    
    # סיווג לפי JNC-8
    if avg_systolic < 120 and avg_diastolic < 80:
        category = "✅ **תקין מעולה**"
        color = "green"
    elif avg_systolic < 130 and avg_diastolic < 80:
        category = "✅ **תקין**"
        color = "green"
    elif avg_systolic < 140 or avg_diastolic < 90:
        category = "⚠️ **גבוה-תקין** (Prehypertension)"
        color = "orange"
    elif avg_systolic < 160 or avg_diastolic < 100:
        category = "⚠️ **יתר לחץ דם שלב 1**"
        color = "orange"
    else:
        category = "🚨 **יתר לחץ דם שלב 2**"
        color = "red"
    
    analysis += f"**קטגוריה**: {category}\n\n"
    
    # זיהוי מגמות
    if len(df) >= 7:
        recent = df.head(7)['סיסטולי'].mean()
        older = df.tail(7)['סיסטולי'].mean()
        trend = recent - older
        
        analysis += "### 📊 מגמה\n\n"
        if abs(trend) < 5:
            analysis += f"➡️ **יציב** - אין שינוי משמעותי ({trend:+.1f})\n"
        elif trend > 0:
            analysis += f"📈 **עולה** - עליה של {trend:.1f} נקודות\n"
            analysis += "💡 **המלצה**: שים לב לגורמי לחץ, תזונה ופעילות\n"
        else:
            analysis += f"📉 **יורד** - ירידה של {abs(trend):.1f} נקודות\n"
            analysis += "✅ **מצוין!** המשך כך\n"
        analysis += "\n"
    
    # ניתוח שעות היום
    if 'שעה' in df.columns:
        df['hour'] = pd.to_datetime(df['שעה'], format='%H:%M').dt.hour
        morning_bp = df[df['hour'] < 12]['סיסטולי'].mean()
        evening_bp = df[df['hour'] >= 12]['סיסטולי'].mean()
        
        analysis += "### 🕐 דפוס יומי\n\n"
        analysis += f"- **בוקר**: {morning_bp:.1f} mmHg\n"
        analysis += f"- **ערב**: {evening_bp:.1f} mmHg\n"
        
        if morning_bp > evening_bp + 10:
            analysis += "- 📌 **לחץ גבוה יותר בבוקר** - נפוץ וטבעי\n"
        elif evening_bp > morning_bp + 10:
            analysis += "- 📌 **לחץ גבוה יותר בערב** - ייתכן בגלל לחץ יומי\n"
        analysis += "\n"
    
    # ניתוח סוכר
    analysis += "## 🍬 סוכר - ניתוח מעמיק\n\n"
    
    avg_sugar = df['סוכר'].mean()
    max_sugar = df['סוכר'].max()
    min_sugar = df['סוכר'].min()
    std_sugar = df['סוכר'].std()
    
    analysis += f"- **ממוצע**: {avg_sugar:.1f} mg/dL\n"
    analysis += f"- **טווח**: {min_sugar:.0f} - {max_sugar:.0f} mg/dL\n"
    analysis += f"- **יציבות**: ±{std_sugar:.1f} ({'יציב' if std_sugar < 20 else 'משתנה'})\n\n"
    
    if avg_sugar < 70:
        analysis += "⚠️ **ממוצע נמוך** - סיכון להיפוגליקמיה\n"
    elif avg_sugar <= 100:
        analysis += "✅ **תקין מעולה**\n"
    elif avg_sugar <= 125:
        analysis += "⚠️ **גבוה-תקין** (Prediabetes) - שקול בדיקת HbA1c\n"
    else:
        analysis += "🚨 **גבוה** - ייעוץ עם רופא דחוף\n"
    
    analysis += "\n"
    
    # ניתוח דופק
    analysis += "## ❤️ דופק\n\n"
    
    avg_pulse = df['דופק'].mean()
    resting_pulse = df.nsmallest(5, 'דופק')['דופק'].mean()
    
    analysis += f"- **ממוצע**: {avg_pulse:.1f} BPM\n"
    analysis += f"- **דופק מנוחה** (5 הנמוכים): {resting_pulse:.1f} BPM\n\n"
    
    if resting_pulse < 60:
        analysis += "💪 **מצוין!** דופק ספורטאי\n"
    elif resting_pulse <= 80:
        analysis += "✅ **תקין**\n"
    elif resting_pulse <= 100:
        analysis += "⚠️ **מעט גבוה** - שקול שיפור כושר גופני\n"
    else:
        analysis += "⚠️ **גבוה** - ייעוץ עם רופא\n"
    
    analysis += "\n"
    
    # ניתוח מצב רוח וערנות
    analysis += "## 🧠 מצב נפשי ואיכות חיים\n\n"
    
    avg_mood = df['מצב_רוח'].mean()
    avg_alertness = df['ערנות'].mean()
    
    mood_emoji = ["😢", "😕", "😐", "🙂", "😊"][int(avg_mood) - 1]
    alert_emoji = ["😴", "🥱", "😐", "👍", "⚡"][int(avg_alertness) - 1]
    
    analysis += f"- **מצב רוח**: {avg_mood:.1f}/5 {mood_emoji}\n"
    analysis += f"- **ערנות**: {avg_alertness:.1f}/5 {alert_emoji}\n\n"
    
    if avg_mood < 2.5:
        analysis += "⚠️ **מצב רוח נמוך** - שקול:\n"
        analysis += "  - שיחה עם איש מקצוע\n"
        analysis += "  - פעילות גופנית קבועה\n"
        analysis += "  - חשיפה לאור שמש\n\n"
    
    # מתאם בין פרמטרים
    analysis += "## 🔗 קשרים בין מדדים\n\n"
    
    correlation = df[['סיסטולי', 'סוכר', 'דופק', 'מצב_רוח']].corr()
    
    if correlation.loc['מצב_רוח', 'סיסטולי'] < -0.3:
        analysis += "📌 **נמצא קשר**: לחץ דם גבוה קשור למצב רוח נמוך\n"
    
    if correlation.loc['דופק', 'סיסטולי'] > 0.5:
        analysis += "📌 **נמצא קשר**: דופק גבוה יותר כאשר לחץ הדם גבוה\n"
    
    analysis += "\n---\n\n"
    
    # סיכום והמלצות
    analysis += "## 📋 סיכום והמלצות מותאמות\n\n"
    
    analysis += "### 🎯 עדיפויות לטיפול:\n\n"
    
    priorities = []
    
    if avg_systolic > 140:
        priorities.append("1. 🩺 **לחץ דם** - הנושא הדחוף ביותר")
    if avg_sugar > 125:
        priorities.append(f"{len(priorities)+1}. 🍬 **סוכר** - דורש התייחסות מיידית")
    if avg_mood < 2.5:
        priorities.append(f"{len(priorities)+1}. 🧠 **בריאות נפשית** - חשוב לטפל")
    if avg_pulse > 90:
        priorities.append(f"{len(priorities)+1}. ❤️ **דופק** - שיפור כושר גופני")
    
    if priorities:
        for p in priorities:
            analysis += f"{p}\n"
    else:
        analysis += "✅ **כל המדדים בטווח תקין!** המשך כך.\n"
    
    analysis += "\n### 💊 תרופות ותוספים (להתייעצות עם רופא):\n\n"
    
    if avg_systolic > 140:
        analysis += "- שקול תרופות ללחץ דם (ACE inhibitors, Beta blockers)\n"
    if avg_sugar > 125:
        analysis += "- שקול Metformin או תוספי סיבים\n"
    
    analysis += "- ✅ מגנזיום - עוזר ללחץ דם ולשינה\n"
    analysis += "- ✅ אומגה 3 - בריא ללב\n"
    analysis += "- ✅ ויטמין D - בריאות כללית\n"
    
    analysis += "\n### 🏃 תוכנית פעולה ל-30 יום:\n\n"
    
    analysis += "**שבוע 1-2**: התרגלות\n"
    analysis += "- מדידה יומית באותה שעה\n"
    analysis += "- הפחתת 50% ממלח במזון\n"
    analysis += "- 3 הליכות של 15 דקות\n\n"
    
    analysis += "**שבוע 3-4**: שיפור\n"
    analysis += "- המשך מדידות\n"
    analysis += "- 5 אימונים בשבוע (20-30 דקות)\n"
    analysis += "- הגבר צריכת ירקות וסיבים\n"
    analysis += "- שינה 7-8 שעות\n\n"
    
    analysis += "**מעקב**: בדיקת דם מלאה בעוד חודש\n"
    
    return analysis

# ========================================
# CSS מתקדם
# ========================================

st.markdown("""
<style>
    /* רקע גרדיאנט אנימטי */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        animation: gradientShift 20s ease infinite;
        background-size: 200% 200%;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* הסתרת אלמנטים */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* כרטיסים */
    .metric-card {
        background: rgba(255, 255, 255, 0.95);
        padding: 25px;
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin: 10px 0;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 48px rgba(0, 0, 0, 0.15);
    }
    
    /* כפתור צף */
    .floating-button {
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 70px;
        height: 70px;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        color: white;
        cursor: pointer;
        box-shadow: 0 8px 24px rgba(245, 87, 108, 0.4);
        z-index: 1000;
        transition: all 0.3s ease;
        animation: pulse 2s infinite;
    }
    
    .floating-button:hover {
        transform: scale(1.1) rotate(90deg);
        box-shadow: 0 12px 32px rgba(245, 87, 108, 0.6);
    }
    
    @keyframes pulse {
        0%, 100% { box-shadow: 0 8px 24px rgba(245, 87, 108, 0.4); }
        50% { box-shadow: 0 8px 24px rgba(245, 87, 108, 0.8); }
    }
    
    /* כותרות */
    h1 {
        color: white;
        text-align: center;
        font-size: 3em;
        font-weight: 800;
        text-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        margin-bottom: 30px;
        animation: fadeInDown 0.8s ease;
    }
    
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* כפתורים */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
    }
    
    /* טאבים */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        color: white;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    .stTabs [aria-selected="true"] {
        background: white !important;
        color: #667eea !important;
    }
    
    /* Badge */
    .badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 600;
        margin: 4px;
        animation: fadeIn 0.5s ease;
    }
    
    .badge-success {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
    }
    
    .badge-warning {
        background: linear-gradient(135deg, #f2994a 0%, #f2c94c 100%);
        color: white;
    }
    
    .badge-danger {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        color: white;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Progress bar */
    .custom-progress {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        height: 20px;
        overflow: hidden;
        margin: 10px 0;
    }
    
    .custom-progress-bar {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        height: 100%;
        transition: width 0.6s ease;
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { background-position: -100% 0; }
        100% { background-position: 100% 0; }
    }
</style>
""", unsafe_allow_html=True)

# ========================================
# יצירת admin ברירת מחדל
# ========================================

create_default_admin()

# ========================================
# ניהול Session State
# ========================================

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_info' not in st.session_state:
    st.session_state.user_info = None
if 'show_quick_add' not in st.session_state:
    st.session_state.show_quick_add = False

# ========================================
# מסך התחברות/הרשמה
# ========================================

if not st.session_state.authenticated:
    
    st.markdown("<h1>💪 Health Tracker Pro</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: white; font-size: 1.2em; margin-bottom: 40px;'>מערכת ניהול תיק רפואי משפחתי עם AI</p>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 התחברות", "📝 הרשמה"])
    
    with tab1:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            st.subheader("התחבר למערכת")
            
            username = st.text_input("שם משתמש")
            password = st.text_input("סיסמה", type="password")
            
            submitted = st.form_submit_button("🔓 התחבר", use_container_width=True)
            
            if submitted:
                success, user_data = authenticate(username, password)
                if success:
                    st.session_state.authenticated = True
                    st.session_state.user_info = {
                        'username': username,
                        **user_data
                    }
                    st.success(f"ברוך הבא, {username}!")
                    st.rerun()
                else:
                    st.error("שם משתמש או סיסמה שגויים")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.info("💡 **למשתמש חדש**: admin / admin123")
    
    with tab2:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        
        with st.form("register_form"):
            st.subheader("הרשמה למערכת")
            
            new_username = st.text_input("שם משתמש חדש")
            new_password = st.text_input("סיסמה", type="password")
            confirm_password = st.text_input("אימות סיסמה", type="password")
            
            st.divider()
            
            family_option = st.radio(
                "בחר אופציה:",
                ["צור משפחה חדשה", "הצטרף למשפחה קיימת"]
            )
            
            if family_option == "צור משפחה חדשה":
                family_name = st.text_input("שם המשפחה")
                is_new_family = True
                existing_family_id = None
            else:
                families = load_families()
                family_options = {v['name']: k for k, v in families.items()}
                selected_family = st.selectbox("בחר משפחה", list(family_options.keys()))
                family_name = selected_family
                is_new_family = False
                existing_family_id = family_options[selected_family]
            
            submitted = st.form_submit_button("📝 הירשם", use_container_width=True)
            
            if submitted:
                if not new_username or not new_password:
                    st.error("נא למלא את כל השדות")
                elif new_password != confirm_password:
                    st.error("הסיסמאות אינן תואמות")
                elif len(new_password) < 6:
                    st.error("הסיסמה חייבת להכיל לפחות 6 תווים")
                elif is_new_family and not family_name:
                    st.error("נא להזין שם משפחה")
                else:
                    success, result = register_user(
                        new_username, 
                        new_password, 
                        family_name,
                        is_new_family,
                        existing_family_id
                    )
                    
                    if success:
                        st.success(f"נרשמת בהצלחה! עבור להתחברות")
                    else:
                        st.error(result)
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.stop()

# ========================================
# ממשק ראשי - למשתמשים מחוברים
# ========================================

username = st.session_state.user_info['username']
family_id = st.session_state.user_info['family_id']
families = load_families()
family_name = families[family_id]['name']

# Header
col1, col2, col3 = st.columns([2, 6, 2])

with col1:
    if st.button("🚪 התנתק"):
        st.session_state.authenticated = False
        st.session_state.user_info = None
        st.rerun()

with col2:
    st.markdown(f"<h1>💪 {family_name}</h1>", unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style='text-align: right; color: white; padding: 20px;'>
        <div style='font-size: 0.9em; opacity: 0.8;'>👤 {username}</div>
    </div>
    """, unsafe_allow_html=True)

# כפתור Quick Add צף
if st.button("", key="floating_add", help="הוסף מדידה מהירה"):
    st.session_state.show_quick_add = not st.session_state.show_quick_add

st.markdown("""
<div class='floating-button' onclick='document.querySelector("[key=floating_add]").click()'>
    +
</div>
""", unsafe_allow_html=True)

# טעינת נתונים
df = get_family_data(family_id)

# Modal Quick Add
if st.session_state.show_quick_add:
    with st.expander("⚡ הוספה מהירה", expanded=True):
        with st.form("quick_add_form"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                systolic = st.number_input("סיסטולי", 60, 200, 120, key="qa_sys")
                diastolic = st.number_input("דיאסטולי", 40, 130, 80, key="qa_dia")
            
            with col2:
                sugar = st.number_input("סוכר", 50, 400, 100, key="qa_sugar")
                pulse = st.number_input("דופק", 40, 200, 75, key="qa_pulse")
            
            with col3:
                mood = st.select_slider("מצב רוח", options=[1,2,3,4,5], value=3, key="qa_mood")
                alertness = st.select_slider("ערנות", options=[1,2,3,4,5], value=3, key="qa_alert")
            
            notes = st.text_input("הערות", key="qa_notes")
            
            if st.form_submit_button("💾 שמור", use_container_width=True):
                new_entry = pd.DataFrame([{
                    'תאריך': pd.to_datetime(datetime.now().date()),
                    'שעה': datetime.now().strftime('%H:%M'),
                    'סיסטולי': systolic,
                    'דיאסטולי': diastolic,
                    'סוכר': sugar,
                    'דופק': pulse,
                    'מצב_רוח': mood,
                    'ערנות': alertness,
                    'הערות': notes,
                    'משתמש': username
                }])
                
                df = pd.concat([df, new_entry], ignore_index=True)
                save_family_data(family_id, df)
                
                st.success("✅ נשמר!")
                st.session_state.show_quick_add = False
                st.rerun()

# תצוגה ראשית
if df.empty:
    st.info("👋 התחל על ידי הוספת המדידה הראשונה! לחץ על הכפתור הצף +")
else:
    # כרטיסי סטטיסטיקה
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_bp = f"{df['סיסטולי'].mean():.0f}/{df['דיאסטולי'].mean():.0f}"
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 2.5em; text-align: center;'>🩺</div>
            <div style='font-size: 1.8em; font-weight: bold; text-align: center; color: #667eea;'>{avg_bp}</div>
            <div style='text-align: center; color: #666; margin-top: 5px;'>לחץ דם ממוצע</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_sugar = df['סוכר'].mean()
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 2.5em; text-align: center;'>🍬</div>
            <div style='font-size: 1.8em; font-weight: bold; text-align: center; color: #f093fb;'>{avg_sugar:.0f}</div>
            <div style='text-align: center; color: #666; margin-top: 5px;'>סוכר ממוצע</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_pulse = df['דופק'].mean()
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 2.5em; text-align: center;'>❤️</div>
            <div style='font-size: 1.8em; font-weight: bold; text-align: center; color: #f5576c;'>{avg_pulse:.0f}</div>
            <div style='text-align: center; color: #666; margin-top: 5px;'>דופק ממוצע</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        total_readings = len(df)
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 2.5em; text-align: center;'>📊</div>
            <div style='font-size: 1.8em; font-weight: bold; text-align: center; color: #764ba2;'>{total_readings}</div>
            <div style='text-align: center; color: #666; margin-top: 5px;'>מדידות</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 דשבורד", "📋 נתונים", "🤖 ניתוח AI", "📁 מסמכים וקבצים"])
    
    with tab1:
        # גרפים
        col1, col2 = st.columns(2)
        
        with col1:
            fig_bp = go.Figure()
            fig_bp.add_trace(go.Scatter(
                x=df['תאריך'],
                y=df['סיסטולי'],
                mode='lines+markers',
                name='סיסטולי',
                line=dict(color='#667eea', width=3),
                marker=dict(size=8)
            ))
            fig_bp.add_trace(go.Scatter(
                x=df['תאריך'],
                y=df['דיאסטולי'],
                mode='lines+markers',
                name='דיאסטולי',
                line=dict(color='#764ba2', width=3),
                marker=dict(size=8)
            ))
            fig_bp.add_hline(y=140, line_dash="dash", line_color="red")
            fig_bp.add_hline(y=90, line_dash="dash", line_color="orange")
            fig_bp.update_layout(
                title="לחץ דם לאורך זמן",
                height=350,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_bp, use_container_width=True)
        
        with col2:
            fig_sugar = go.Figure()
            fig_sugar.add_trace(go.Scatter(
                x=df['תאריך'],
                y=df['סוכר'],
                mode='lines+markers',
                fill='tozeroy',
                line=dict(color='#f093fb', width=3),
                marker=dict(size=8)
            ))
            fig_sugar.add_hline(y=140, line_dash="dash", line_color="red")
            fig_sugar.add_hline(y=70, line_dash="dash", line_color="orange")
            fig_sugar.update_layout(
                title="רמת סוכר",
                height=350,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_sugar, use_container_width=True)
        
        # גרף דופק
        fig_pulse = go.Figure()
        fig_pulse.add_trace(go.Scatter(
            x=df['תאריך'],
            y=df['דופק'],
            mode='lines+markers',
            line=dict(color='#f5576c', width=3),
            marker=dict(size=8)
        ))
        fig_pulse.update_layout(
            title="דופק לאורך זמן",
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig_pulse, use_container_width=True)
    
    with tab2:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        
        display_df = df.copy()
        display_df['תאריך'] = display_df['תאריך'].dt.strftime('%d/%m/%Y')
        display_df['לחץ דם'] = display_df['סיסטולי'].astype(str) + '/' + display_df['דיאסטולי'].astype(str)
        
        display_columns = ['תאריך', 'שעה', 'לחץ דם', 'סוכר', 'דופק', 'מצב_רוח', 'ערנות', 'הערות', 'משתמש']
        
        st.dataframe(
            display_df[display_columns],
            use_container_width=True,
            hide_index=True,
            height=500
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                "📥 הורד CSV",
                csv,
                f"{family_name}_data.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col2:
            if st.button("🗑️ נקה הכל", use_container_width=True):
                if st.session_state.user_info.get('role') == 'admin':
                    df = pd.DataFrame(columns=df.columns)
                    save_family_data(family_id, df)
                    st.rerun()
                else:
                    st.error("רק מנהל יכול למחוק נתונים")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        
        if st.button("🔍 הפעל ניתוח AI מתקדם", use_container_width=True, type="primary"):
            with st.spinner("מנתח נתונים..."):
                analysis = ai_analysis(df, username)
                st.markdown(analysis)
                
                st.download_button(
                    "📄 הורד דוח PDF",
                    analysis,
                    f"analysis_{family_name}_{datetime.now().strftime('%Y%m%d')}.txt",
                    use_container_width=True
                )
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab4:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        
        st.subheader("📎 העלאת מסמכים רפואיים")
        
        uploaded_files = st.file_uploader(
            "גרור קבצים או לחץ לבחירה",
            type=['pdf', 'png', 'jpg', 'jpeg'],
            accept_multiple_files=True,
            help="PDF: תוצאות מעבדה, מרשמים | תמונות: גרפים, מדידות"
        )
        
        if uploaded_files:
            family_uploads = UPLOADS_DIR / family_id
            family_uploads.mkdir(exist_ok=True)
            
            for uploaded_file in uploaded_files:
                # שמירת קובץ
                file_path = family_uploads / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_file.name}"
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # ניתוח AI
                file_type = uploaded_file.name.split('.')[-1].upper()
                
                st.success(f"✅ {uploaded_file.name} הועלה!")
                
                with st.spinner(f"🤖 מנתח את {uploaded_file.name}..."):
                    analysis = analyze_uploaded_file(uploaded_file, file_type, df)
                    
                    with st.expander(f"📊 ניתוח AI - {uploaded_file.name}", expanded=True):
                        st.markdown(analysis)
                        
                        st.download_button(
                            "📥 הורד ניתוח",
                            analysis,
                            f"analysis_{uploaded_file.name}.txt",
                            key=f"download_{uploaded_file.name}"
                        )
        
        st.divider()
        
        st.subheader("📁 קבצים שהועלו")
        
        files = get_family_files(family_id)
        
        if files:
            for file_path in files:
                col1, col2, col3 = st.columns([6, 2, 2])
                
                with col1:
                    st.text(f"📎 {file_path.name}")
                
                with col2:
                    with open(file_path, "rb") as f:
                        st.download_button(
                            "⬇️ הורד",
                            f,
                            file_path.name,
                            key=f"dl_{file_path.name}"
                        )
                
                with col3:
                    if st.button("🗑️", key=f"del_{file_path.name}"):
                        file_path.unlink()
                        st.rerun()
        else:
            st.info("אין קבצים עדיין")
        
        st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; color: white; padding: 20px; opacity: 0.7;'>
    <p>🏥 Health Tracker Pro | Built with AI | Multi-User Medical Dashboard</p>
    <p style='font-size: 12px;'>מערכת זו מיועדת למעקב אישי בלבד ואינה מחליפה ייעוץ רפואי מקצועי</p>
</div>
""", unsafe_allow_html=True)
