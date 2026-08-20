# Epic Place Main Bot

בוט דיסקורד מלא בעברית עם Slash Commands.

## תכונות

- ✅ מערכת XP + רמות + חנות
- ✅ דרופים אקראיים
- ✅ קזינו (Coinflip, Slots, Dice)
- ✅ נחש את המספר
- ✅ הגרלות
- ✅ מערכת טיקטים מתקדמת (4 סוגים)
- ✅ התראות בוסטרים
- ✅ מובילי XP + מובילי טיקטים
- ✅ `!h` לתיוג Staff
- ✅ בדיקת Veteran (מעל חודש)

---

## התקנה מהירה

### 1. צור בוט ב-Discord Developer Portal
1. לך ל: https://discord.com/developers/applications
2. לחץ **New Application** → תן שם (Epic Place Main Bot)
3. לך ל-**Bot** → **Add Bot**
4. העתק את ה-**Token**
5. הפעל את ה-Intents הבאים:
   - Presence Intent
   - Server Members Intent
   - Message Content Intent

### 2. הזמן את הבוט לשרת
ב-OAuth2 → URL Generator:
- Scopes: `bot` + `applications.commands`
- Permissions: Administrator (או הרשאות מתאימות)
העתק את הקישור והזמן לשרת.

### 3. התקנת הקוד

```bash
# התקן Python 3.10+
pip install -r requirements.txt
```

### 4. הגדרת טוקן
צור קובץ `.env` בתיקייה הראשית:

```
DISCORD_TOKEN=הטוקן_שלך_כאן
```

### 5. התאמת רולים (חשוב!)
פתח את `config.py` ושנה את שמות הרולים לפי השרת שלך:

```python
STAFF_ROLE_NAME = "Staff"
HIGH_STAFF_ROLE_NAME = "High Staff"
MANAGERS_ROLE_NAME = "Managers"
```

### 6. הרצה
```bash
python bot.py
```

---

## פקודות חשובות

| פקודה | תיאור |
|-------|--------|
| `/ticket-panel` | שולח את פאנל הטיקטים (אדמין) |
| `/xp` | בדיקת XP |
| `/shop` | חנות |
| `/giveaway` | יצירת הגרלה |
| `/leaderboard-xp` | מובילי XP |
| `/leaderboard-tickets` | מובילי טיקטים |
| `/veteran` | בדיקת Veteran |
| `!h` | תיוג Staff + High Staff |

---

## הערות

- הבוט יוצר אוטומטית קטגוריה בשם `🎫 טיקטים`
- ערוץ בוסטרים צריך להיקרא `booster-alerts` (או שנה ב-config)
- כל הנתונים נשמרים ב-`data/bot.db`

בהצלחה! 🚀
