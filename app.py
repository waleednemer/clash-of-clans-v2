from flask import Flask, render_template
import requests
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

# =========================
# تحميل ملف .env
# =========================
load_dotenv()

app = Flask(__name__)

# =========================
# 🔑 API TOKEN
# =========================
TOKEN = os.getenv("CLASH_TOKEN")


headers = {
    "Authorization": f"Bearer {TOKEN}"
}

# =========================
# 🖤 جنود الإكسير الداكن
# =========================
DARK_TROOPS = {
    "Minion",
    "Hog Rider",
    "Valkyrie",
    "Golem",
    "Witch",
    "Lava Hound",
    "Bowler",
    "Miner",
    "Ice Golem",
    "Headhunter"
}

# =========================
# 🏰 آلات الحصار
# =========================
SIEGE_MACHINES = {
    "Wall Wrecker",
    "Battle Blimp",
    "Stone Slammer",
    "Siege Barracks",
    "Log Launcher",
    "Flame Flinger",
    "Battle Drill",
    "Troop Launcher"
}

# =========================
# 🐶 الحيوانات الأليفة
# =========================
PETS = {
    "L.A.S.S.I",
    "Mighty Yak",
    "Electro Owl",
    "Unicorn",
    "Phoenix",
    "Frosty",
    "Diggy",
    "Poison Lizard",
    "Spirit Fox",
    "Angry Jelly"
}

# =========================
# ⭐ الجنود الخارقة
# =========================
SUPER_TROOPS = {
    "Super Barbarian",
    "Super Archer",
    "Super Wall Breaker",
    "Super Giant",
    "Sneaky Goblin",
    "Super Miner",
    "Rocket Balloon",
    "Inferno Dragon",
    "Super Valkyrie",
    "Super Witch",
    "Super Bowler",
    "Super Dragon",
    "Super Wizard",
    "Super Minion",
    "Super Hog Rider",
    "Super Yeti"
}

# =========================
# 🏠 قوات البنّاء
# =========================
BUILDER_TROOPS = {
    "Raged Barbarian",
    "Sneaky Archer",
    "Beta Minion",
    "Boxer Giant",
    "Bomber",
    "Cannon Cart",
    "Night Witch",
    "Drop Ship",
    "Power P.E.K.K.A",
    "Hog Glider"
}

# =========================
# 🌍 الترجمة
# =========================
NAME_TRANSLATION = {

    "Barbarian King": "👑 الملك البربري",
    "Archer Queen": "🏹 ملكة الرماة",
    "Grand Warden": "🧙 الحارس العظيم",
    "Royal Champion": "⚔️ البطلة الملكية",

    "Barbarian": "⚔️ البربري",
    "Archer": "🏹 الرامية",
    "Giant": "🛡️ العملاق",
    "Goblin": "💰 الغوبلن",
    "Wizard": "🧙 الساحر",
    "Dragon": "🐉 التنين",

    "Minion": "👾 التابع",
    "Hog Rider": "🐗 راكب الخنزير",

    "Lightning Spell": "⚡ تعويذة البرق",
    "Healing Spell": "💚 تعويذة العلاج",
    "Rage Spell": "🔥 تعويذة الغضب"
}

# =========================
# 🌍 ترجمة الاسم
# =========================
def translate_name(name):
    return NAME_TRANSLATION.get(name, name)

# =========================
# ⏳ حساب الوقت المتبقي
# =========================
def calculate_remaining_time(end_time):

    try:

        war_end = datetime.strptime(
            end_time,
            "%Y%m%dT%H%M%S.000Z"
        ).replace(tzinfo=timezone.utc)

        now = datetime.now(timezone.utc)

        diff = war_end - now

        total_seconds = int(diff.total_seconds())

        if total_seconds <= 0:
            return "انتهت الحرب"

        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60

        if days > 0:
            return f"{days} يوم و {hours} ساعة"

        elif hours > 0:
            return f"{hours} ساعة و {minutes} دقيقة"

        else:
            return f"{minutes} دقيقة"

    except:
        return "غير معروف"

# =========================
# 💙 تقسيم القوات
# =========================
def split_troops(troops):

    elixir = []
    dark = []
    siege = []
    super_troops = []
    builder = []
    pets = []

    for t in troops:

        name = t.get("name", "")

        if name in PETS:
            pets.append(t)

        elif name in SIEGE_MACHINES:
            siege.append(t)

        elif name in SUPER_TROOPS:
            super_troops.append(t)

        elif name in BUILDER_TROOPS:
            builder.append(t)

        elif name in DARK_TROOPS:
            dark.append(t)

        else:
            elixir.append(t)

    return elixir, dark, siege, super_troops, builder, pets

# =========================
# 🧠 التحليل
# =========================
def analyze(data):

    heroes = data.get("heroes", [])
    spells = data.get("spells", [])
    pets = data.get("pets", [])

    hero_avg = sum(h.get("level", 0) for h in heroes) / len(heroes) if heroes else 0

    spell_avg = sum(s.get("level", 0) for s in spells) / len(spells) if spells else 0

    pet_avg = sum(p.get("level", 0) for p in pets) / len(pets) if pets else 0

    th = data.get("townHallLevel", 0)

    score = min(
        100,
        hero_avg * 3 +
        spell_avg * 2 +
        pet_avg * 2 +
        th * 5
    )

    if score >= 80:
        rank = "🔥 أسطوري"

    elif score >= 60:
        rank = "⭐ قوي"

    elif score >= 40:
        rank = "👍 متوسط"

    else:
        rank = "⚠️ ضعيف"

    return {
        "score": round(score, 2),
        "th": th,
        "rank": rank
    }

# =========================
# 🌐 الصفحة الرئيسية
# =========================
@app.route("/")
def home():

    tag = "%23QLYUU9VGL"

    # =========================
    # 🧍 بيانات اللاعب
    # =========================
    player_url = f"https://api.clashofclans.com/v1/players/{tag}"

    player_response = requests.get(
        player_url,
        headers=headers
    )

    data = player_response.json()

    if "reason" in data:
        return data

    # =========================
    # 🏰 بيانات القبيلة
    # =========================
    clan_data = {}
    clan_members = []
    leader_name = "غير معروف"

    # =========================
    # ⚔️ الحرب الحالية
    # =========================
    war_state = "لا توجد حرب"
    war_time_left = "غير معروف"

    if data.get("clan"):

        clan_tag = data["clan"]["tag"].replace("#", "%23")

        # =========================
        # 🏰 معلومات القبيلة
        # =========================
        clan_url = f"https://api.clashofclans.com/v1/clans/{clan_tag}"

        clan_response = requests.get(
            clan_url,
            headers=headers
        )

        clan_data = clan_response.json()

        # =========================
        # 👥 أعضاء القبيلة
        # =========================
        members_url = f"https://api.clashofclans.com/v1/clans/{clan_tag}/members"

        members_response = requests.get(
            members_url,
            headers=headers
        )

        members_data = members_response.json()

        clan_members = members_data.get("items", [])

        # =========================
        # 👑 القائد
        # =========================
        for member in clan_members:

            if member.get("role") == "leader":

                leader_name = member.get("name")

                break

        # =========================
        # ⚔️ الحرب الحالية
        # =========================
        war_url = f"https://api.clashofclans.com/v1/clans/{clan_tag}/currentwar"

        war_response = requests.get(
            war_url,
            headers=headers
        )

        war_data = war_response.json()

        if "reason" not in war_data:

            war_state = war_data.get(
                "state",
                "غير معروف"
            )

            end_time = war_data.get("endTime")

            if end_time:
                war_time_left = calculate_remaining_time(end_time)

    # =========================
    # 🧠 التحليل
    # =========================
    ai = analyze(data)

    # =========================
    # 💙 تقسيم القوات
    # =========================
    elixir_troops, dark_troops, siege_machines, super_troops, builder_troops, pets = split_troops(
        data.get("troops", [])
    )

    # =========================
    # 👷 عدد العمال
    # =========================
    builder_huts = data.get(
        "builderHallLevel",
        0
    )

    # =========================
    # 🌍 معلومات القبيلة
    # =========================
    clan_location = clan_data.get(
        "location",
        {}
    ).get(
        "name",
        "غير معروف"
    )

    # ✅ لغة القبيلة
    clan_language = clan_data.get(
        "chatLanguage",
        {}
    ).get(
        "name",
        "غير معروف"
    )

    clan_type = clan_data.get(
        "type",
        "غير معروف"
    )

    clan_league = clan_data.get(
        "warLeague",
        {}
    ).get(
        "name",
        "غير معروف"
    )

    required_th = clan_data.get(
        "requiredTownhallLevel",
        "غير معروف"
    )

    # ✅ الدوري المطلوب
    required_trophies = clan_data.get(
        "requiredTrophies",
        0
    )

    members_count = clan_data.get(
        "members",
        0
    )

    war_wins = clan_data.get(
        "warWins",
        0
    )

    war_losses = clan_data.get(
        "warLosses",
        0
    )

    war_ties = clan_data.get(
        "warTies",
        0
    )

    total_wars = war_wins + war_losses + war_ties

    # =========================
    # 💎 الموارد
    # =========================
    # ⚠️ Clash API لا تسمح بها
    gems = "غير متوفر"
    gold = "غير متوفر"
    elixir = "غير متوفر"
    dark_elixir = "غير متوفر"

    # =========================
    # 🚀 إرسال البيانات
    # =========================
    return render_template(

        "index.html",

        data=data,
        clan=clan_data,
        ai=ai,

        translate_name=translate_name,

        elixir_troops=elixir_troops,
        dark_troops=dark_troops,
        siege_machines=siege_machines,
        super_troops=super_troops,
        builder_troops=builder_troops,
        pets=pets,

        clan_members=clan_members,
        leader_name=leader_name,

        clan_location=clan_location,
        clan_language=clan_language,
        clan_type=clan_type,
        clan_league=clan_league,
        required_th=required_th,
        required_trophies=required_trophies,

        members_count=members_count,

        war_wins=war_wins,
        war_losses=war_losses,
        war_ties=war_ties,
        total_wars=total_wars,

        war_state=war_state,
        war_time_left=war_time_left,

        builder_huts=builder_huts,

        gems=gems,
        gold=gold,
        elixir=elixir,
        dark_elixir=dark_elixir
    )

# =========================
# 🚀 تشغيل التطبيق
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)