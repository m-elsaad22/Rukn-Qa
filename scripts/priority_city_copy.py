"""Service-family copy so city pages do not share one 19-H2 skeleton. Never used for post 2973."""
from __future__ import annotations

from city_profiles import PACK_CITY, PROFILES


PRIORITY_PTYPES = {
    "leak_water",
    "leak_pipe",
    "poolleak",
    "acleak",
    "gasleak",
    "insul_roof",
    "cleaning",
    "chimney",
    "chamber",
    "postcon",
    "facade",
    "marble",
    "ceramic",
    "poolclean",
    "tankclean",
    "disinfect",
    "pest",
    "pest_cockroach",
    "pest_termite",
    "pest_bedbug",
    "pest_rodent",
    "pest_scorpion",
    "pest_agri",
    "birds",
    "garden",
    "trees",
    "outdoor",
    "paint",
    "build",
    "restore",
    "kitchen",
}


def family_for(title: str, slug: str, ptype: str) -> str:
    blob = f"{title} {slug}"
    if "جبس" in title or "jbs" in (slug or "") or "gypsum" in (slug or "") or "أسقف مستعارة" in title:
        return "gypsum"
    if "ترميم حمام" in title or "bathroom-restoration" in (slug or "") or "trmym-hmamat" in (slug or ""):
        return "bath"
    if "صيانة عامة" in title or "syanh-aamh" in (slug or "") or "general-maintenance" in (slug or ""):
        return "maint"
    if ptype.startswith("leak") or ptype in ("poolleak", "acleak", "gasleak"):
        return "leak"
    if ptype == "insul_roof" or "عزل أسطح" in title:
        return "roof"
    if ptype in ("pest", "pest_cockroach", "pest_termite", "pest_bedbug", "pest_rodent", "pest_scorpion", "pest_agri"):
        return "pest"
    if ptype == "birds":
        return "birds"
    if ptype in ("garden", "trees", "outdoor"):
        return "garden"
    if ptype == "paint" or "دهان" in title or "صبغ" in title:
        return "paint"
    if ptype in ("cleaning", "chimney", "chamber", "postcon", "facade", "marble", "ceramic", "poolclean", "tankclean", "disinfect"):
        return "cleaning"
    if ptype in ("build", "restore", "kitchen"):
        return "maint"
    return "generic"


def is_priority(title: str, slug: str, ptype: str) -> bool:
    if ptype in PRIORITY_PTYPES:
        return True
    fam = family_for(title, slug, ptype)
    return fam != "generic"


def h2s(fam: str, core: str, city: str) -> dict:
    m = {
        "leak": {
            "hero": f"كشف تسرب في {city} بأجهزة رطوبة — بلا تكسير عشوائي",
            "what": f"ماذا نفحص في مباني {city}؟",
            "when": f"متى تطلب الكشف في {city}؟",
            "signs": f"أثر الماء الذي نراه في {city}",
            "access": f"سطح وخزان وبرج في {city}",
            "climate": f"رطوبة {city} ليست دائماً ليّاً",
            "types": "مواضع الكشف: حمام، خزان، سطح، أرضية",
            "steps": "ترتيب الزيارة: قياس ثم مصدر ثم عرض",
            "mistakes": f"أخطاء تؤجّل المصدر في {city}",
            "cost": "ما يغيّر نطاق الكشف",
            "no": "هذه الصفحة ليست تحويلاً للمقال الوطني",
            "summary": f"خلاصة كشف التسربات في {city}",
        },
        "roof": {
            "hero": f"عزل سطح في {city} بعد الميل والصرف",
            "what": f"سطح {city} ليس متراً واحداً من الشات",
            "when": f"متى تعزل السطح في {city}؟",
            "signs": "ماء راكد، صرف مسدود، غشاء منفصل",
            "access": f"الوصول للسطح في {city}",
            "climate": "حرارة وملح قبل اختيار الخامة",
            "types": "أغشية أو فوم أو عاكس — بعد الفحص",
            "steps": "تجهيز، طبقة، غمر تجريبي إن أمكن",
            "mistakes": "طلاء فوق رطوبة أو إغلاق مصرف",
            "cost": "مساحة وحالة العزل القديم والوصول",
            "no": "لا سعر بالمتر من رسالة بلا صور الميل",
            "summary": f"خلاصة عزل الأسطح في {city}",
        },
        "cleaning": {
            "hero": f"{core} في {city} — غرف وممرات مكتوبة",
            "what": f"ما الذي يُنظَّف داخل {city}؟",
            "when": f"متى تزور الفريق في {city}؟",
            "signs": "غبار تكييف، رمل مدخل، بقع ظاهرة",
            "access": f"برج أو فيلا أو زقاق في {city}",
            "climate": "غبار وملح يغيّران أسلوب المسح",
            "types": f"أنواع العمل داخل {core}",
            "steps": "من المدخل إلى الغرف المتفق عليها",
            "mistakes": "ماء على غبار أسمنت أو حمض على رخام",
            "cost": "عدد الغرف والوصول والمصعد",
            "no": "لا وعد بيت كامل من كلمة تنظيف",
            "summary": f"خلاصة {core} في {city}",
        },
        "pest": {
            "hero": f"مكافحة في {city} بعد تحديد النوع لا رش عام",
            "what": f"أين يظهر النشاط في {city}؟",
            "when": "مطبخ، سرير، خشب أو حوش — قبل المادة",
            "signs": "مسار، فضلات، خشب أجوف، لدغات",
            "access": f"شقة أو فيلا أو ملحق في {city}",
            "climate": "رطوبة الساحل ليست رمّة باب",
            "types": "النوع يحدد أين نضع المادة",
            "steps": "تصنيف، شرح المادة، نقاط متفق عليها",
            "mistakes": "رش المجلس بدل المطبخ أو الطلاء على نخر",
            "cost": "النوع وعدد النقاط والأطفال والطعام",
            "no": "لا إبادة لكل حشرات المدينة من المقال",
            "summary": f"خلاصة المكافحة في {city}",
        },
        "birds": {
            "hero": f"شبك أو طارد حمام في {city} على نقاط الوقوف",
            "what": "مكيفات وواجهات — لا إيذاء عشوائي",
            "when": "فضلات على الوحدة أو أعشاش متكررة",
            "signs": "ريش، تآكل دهان، وقوف يومي",
            "access": f"ارتفاع الوحدة في {city}",
            "climate": "الواجهة الساحلية غير سطح داخلي",
            "types": "شبك قياس أو شرائح طارد",
            "steps": "قياس النقاط ثم تثبيت لا يعيق الصرف",
            "mistakes": "شبك يسدّ صرف المكيف",
            "cost": "عدد الوحدات والارتفاع",
            "no": "ليست مكافحة صراصير مطبخ",
            "summary": f"خلاصة طارد الحمام في {city}",
        },
        "garden": {
            "hero": f"حديقة {city} بعد الملوحة والتربة لا كتالوج صورة",
            "what": f"حوش {city}: تربة وري وظل",
            "when": "عشب احترق، ري غارق، نخلة تلامس السور",
            "signs": "تربة ملحية، صرف ضعيف، ظل مباني",
            "access": f"موقف وخزان ري في {city}",
            "climate": "حرارة السطح وملوحة بعض الأحياء",
            "types": "عشب، ري، نخيل، قص — كل بند يُكتب",
            "steps": "معاينة الحوش ثم مخطط مكتوب",
            "mistakes": "عشب طبيعي فوق ملح بلا غسيل تربة",
            "cost": "المساحة والري القائم ونوع النبات",
            "no": "لا سعر بالمتر من صورة إنستغرام",
            "summary": f"خلاصة الحدائق في {city}",
        },
        "gypsum": {
            "hero": f"جبس بورد في {city} بعد قياس البحر والرطوبة",
            "what": "أسقف وقواطع — ليست دهان غرف",
            "when": "سقف متدلي، رطوبة بقعة، تصميم مجلس",
            "signs": "هبوط لوح، فاصل ظاهر، أثر ماء",
            "access": f"شقة برج أو مجلس فيلا في {city}",
            "climate": "رطوبة السقف تُفحص قبل التركيب",
            "types": "سقف مستعار، قاطع، ثنيات إضاءة",
            "steps": "قياس، هيكل، ألواح، معجون",
            "mistakes": "تثبيت فوق بقعة نشطة",
            "cost": "المتر والارتفاع وعدد الفتحات",
            "no": "كشف التسرب أولاً إن سال السقف",
            "summary": f"خلاصة الجبس في {city}",
        },
        "paint": {
            "hero": f"صبغ في {city} بعد جفاف الجدار لا وجه فوق بلل",
            "what": f"غرف أو واجهة في {city} — النطاق يُكتب",
            "when": "تقشير، بقع، تغيير لون، بعد ترميم",
            "signs": "تزهير أملاح، عفن زاوية، طلاء متساقط",
            "access": f"سلم وشقق ضيقة في {city}",
            "climate": "الشمس والملح يغيّران العينة",
            "types": "داخلي أو خارجي — صفحتان مختلفتان إن لزم",
            "steps": "معجون، أساس، وجوه بعد الجفاف",
            "mistakes": "وجه أخير فوق رطوبة أو غبار طريق",
            "cost": "المساحة والارتفاع وعدد الغرف",
            "no": "لا متر ثابت من الشات",
            "summary": f"خلاصة الصبغ في {city}",
        },
        "maint": {
            "hero": f"صيانة عامة في {city} بقائمة أعطال مكتوبة",
            "what": "بنود ظاهرة لا هدم فيلا من رسالة",
            "when": "شقوق، أبواب، رطوبة واجهة، أعطال متفرقة",
            "signs": "تساقط لياسة، شباك لا يغلق، ميل بلاط",
            "access": f"تنسيق سباكة وكهرباء في {city}",
            "climate": "حرارة قطر تسرّع التمدد والتشقق",
            "types": "قائمة بنود: جدار، باب، دورة، ملحق",
            "steps": "كشف، عرض، تنفيذ بند بند",
            "mistakes": "دهان فوق تسرب أو خلط مقاولين بلا مسؤول",
            "cost": "عدد البنود والارتفاع والخامات",
            "no": "ليست مقاولة بناء برج",
            "summary": f"خلاصة الصيانة العامة في {city}",
        },
        "bath": {
            "hero": f"ترميم حمام في {city} بعد مصدر الماء لا تبليط فوق تسرب",
            "what": "عزل منطقة رطبة ثم تشطيب متفق",
            "when": "بقعة تحت الحمام، تطبيل بلاط، عفن فواصل",
            "signs": "سيراميك مفكوك، سقف الجار، سيليكون منتهٍ",
            "access": f"دور أسفل وشقة جار في {city}",
            "climate": "رطوبة ساحلية تطيل الجفاف",
            "types": "دش فقط أو حمام كامل — مكتوب",
            "steps": "تشخيص المصدر، تجفيف، عزل، تبليط",
            "mistakes": "تجديد ديكور فوق ليّ يقطر",
            "cost": "فك بلاط، مساحة المنطقة، الوصول للأسفل",
            "no": "كشف التسرب إن كان المصدر مخفياً",
            "summary": f"خلاصة ترميم الحمامات في {city}",
        },
    }
    base = {
        "hero": f"{core} في {city} — نطاق مكتوب بعد فهم المبنى",
        "what": f"ماذا يعني {core} هنا؟",
        "when": f"متى تطلب الزيارة في {city}؟",
        "signs": f"علامات نراها في مباني {city}",
        "access": f"كيف نصل ونجدول في {city}؟",
        "climate": "المناخ والمادة",
        "types": f"أنواع العمل داخل {core}",
        "steps": "خطوات الزيارة",
        "mistakes": f"أخطاء تؤجّل الحل في {city}",
        "cost": "ما الذي يغيّر النطاق؟",
        "no": "ما لا نعد به في هذه الصفحة",
        "summary": f"خلاصة {core} في {city}",
    }
    out = dict(base)
    out.update(m.get(fam) or {})
    return out


def extra_html(fam: str, city: str, core: str, prof: dict, ptype: str) -> str:
    areas = prof["areas"]
    buildings = prof["buildings"]
    pack_note = (PACK_CITY.get(ptype) or {}).get(city) or buildings
    blocks = {
        "leak": f"""
<h2>علاقة هذه الصفحة بمقال قطر المتصدر</h2>
<p>منهج الكشف على مستوى الدولة يبقى في <a href="https://www.rukn-eltatawer.com/qa/water-leak-detection-company-in-qatar/">شركة كشف تسربات المياه في قطر</a>. هذه الصفحة تنفيذ في {city}: {pack_note} الأحياء: {areas}. ليست تحويلاً صامتاً ولا نسخة حرفية من المقال الوطني.</p>
<p>في الأبراج نسأل عن تصريح السطح والخزان العلوي. في الفلل نفحص الحمام الظاهر والخزان الأرضي والحوش قبل أي فتح رخام مجلس.</p>
""",
        "roof": f"""
<h2>لماذا السطح في {city} يختلف</h2>
<p>{pack_note} الصرف والميل يظهران في الصور أكثر من اسم الخامة. الغمر التجريبي إن أمكن الماء والوصول يُكتب قبل اليوم حتى لا يفيض على الجار في {areas}.</p>
<p>بقعة سقف بلا أثر سطح ظاهر تُفحص ككشف تسرب لا كعزل بالمتر. المقال الوطني للتسرب يبقى رابطه كما هو.</p>
""",
        "cleaning": f"""
<h2>نطاق الغرف في {city}</h2>
<p>{pack_note} نكتب المجلس والمطبخ والحمامات والنوافذ. الممر المشترك في البرج ليس نطاق الشقة إلا بطلب الإدارة. الرمل من الحوش يُكنس قبل فتح الأبواب في الفلل.</p>
<p>الأحياء التي نسمعها: {areas}. شفاط مطعم أو جلي رخام أو داخل خزان ليست هذه الزيارة إلا بنداً مكتوباً من صفحة أخرى.</p>
""",
        "pest": f"""
<h2>النوع قبل المادة في {city}</h2>
<p>{pack_note} مطبخ شقة غير رمّة باب فيلا وغير بق سرير. المادة تُشرح قبل الاستخدام. الطعام المكشوف والأطفال يُبعدون عن النقاط.</p>
<p>الأحياء: {areas}. لا رش فيلا كاملة من كلمة «حشرات».</p>
""",
        "birds": f"""
<h2>نقاط الوقوف لا رش حوش</h2>
<p>في {city} نقيس وحدات التكييف والرفارف. الشبك لا يعيق صرف المكيف. الفضلات على الوحدة ليست صراصير مطبخ.</p>
""",
        "garden": f"""
<h2>تربة وملوحة {city}</h2>
<p>{pack_note} العشب الطبيعي يفشل فوق ملح بلا غسيل تربة. الري الغارق يخنق الجذر. النخلة التي تلامس السور بند قص لا تنسيق كامل.</p>
<p>الأحياء: {areas}. صورة الحوش من زاويتين تغني عن وعد كتالوج.</p>
""",
        "gypsum": f"""
<h2>رطوبة السقف قبل الألواح في {city}</h2>
<p>هبوط لوح فوق حمام الجار قد يكون ماءً لا جبساً سيئاً. نفحص اليد والبقعة قبل الهيكل. {buildings}</p>
<p>قياس البحر في المجلس يختلف عن ممر شقة ضيق. الفتحات للإضاءة تُعدّ قبل القص.</p>
""",
        "paint": f"""
<h2>جفاف الجدار في {city}</h2>
<p>{pack_note} الوجه الأخير فوق بلل يعيد التقشير. العينة في الظل وفي الشمس. الغبار في الشحانية والملح في الوكرة ليسا نفس الوجه.</p>
<p>الأحياء: {areas}. الغرف غير الواجهة الخارجية.</p>
""",
        "maint": f"""
<h2>قائمة البنود لا شعار صيانة</h2>
<p>في {city} نكتب كل عطل: باب، دورة، شق، ملحق. {buildings} خلط سباكة وكهرباء ودهان في جملة واحدة بلا بنود يعيد الزيارة.</p>
<p>الأحياء: {areas}. الترميم التجميلي فوق تسرب يُرفض حتى يُفحص المصدر.</p>
""",
        "bath": f"""
<h2>المصدر قبل السيراميك في {city}</h2>
<p>بقعة تحت الحمام في الدور الأسفل أو عند الجار أوضح من لون البلاط. نعزل المنطقة الرطبة بعد التجفيف. تبليط فوق ليّ يقطر يعيد الشكوى.</p>
<p>{pack_note} إن كان المصدر مخفياً نذكر <a href="https://www.rukn-eltatawer.com/qa/water-leak-detection-company-in-qatar/">كشف تسربات المياه في قطر</a> دون حذف هذه الصفحة.</p>
""",
    }
    return blocks.get(fam) or ""
