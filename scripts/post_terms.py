#!/usr/bin/env python3
"""Map Qatar posts to city + category terms. Never rewrites post 2973 body."""
from __future__ import annotations

import re

from kayan_article_builder import classify, service_core

LOCKED = 2973

CITIES = [
    ("doha", "الدوحة", ("-doha", "في الدوحة", "aldwhh", "in-doha")),
    ("lusail", "لوسيل", ("-lusail", "في لوسيل")),
    ("al-rayyan", "الريان", ("-al-rayyan", "في الريان")),
    ("al-wakrah", "الوكرة", ("-al-wakrah", "في الوكرة")),
    ("al-khor", "الخور", ("-al-khor", "في الخور")),
    ("umm-salal", "أم صلال", ("-umm-salal", "في أم صلال", "والخيسة")),
    ("al-daayen", "الظعاين", ("-al-daayen", "في الظعاين", "في الضعاين")),
    ("al-shamal", "الشمال", ("-al-shamal", "في الشمال")),
    ("al-shahaniya", "الشحانية", ("-al-shahaniya", "في الشحانية")),
]

CLUSTERS = {
    "cleaning": (
        "خدمات التنظيف",
        "cleaning",
        "مقالات خدمات التنظيف في قطر: مساحات مكتوبة ومعاينة قبل العمل. واتساب للتنسيق.",
    ),
    "pest-control": (
        "خدمات مكافحة الحشرات",
        "pest-control",
        "مقالات مكافحة الحشرات في قطر حسب النوع والمكان. المعاينة تحدد المادة والنطاق.",
    ),
    "leak-detection-and-insulation": (
        "خدمات كشف التسربات والعزل",
        "leak-detection-and-insulation",
        "مقالات كشف التسربات والعزل في قطر بعد الفحص لا تخمين من الشات.",
    ),
    "ac-services": (
        "خدمات التكييف",
        "ac-services",
        "مقالات التكييف في قطر: وحدة مكتوبة، تشخيص ثم نطاق. ليست قائمة بيت صامتة.",
    ),
    "plumbing-services": (
        "خدمات السباكة والمجاري",
        "plumbing-services",
        "مقالات السباكة والتسليك والبيارات في قطر بعد وصف العطل والمكان.",
    ),
    "electrical-services": (
        "خدمات الكهرباء",
        "electrical-services",
        "مقالات الكهرباء والكاميرات والأنظمة في قطر حسب النقاط المكتوبة.",
    ),
    "maintenance": (
        "خدمات الصيانة المنزلية والأجهزة",
        "maintenance",
        "مقالات صيانة الأجهزة والمصاعد والأبواب في قطر لجهاز أو عطل مكتوب.",
    ),
    "installation-and-finishing": (
        "خدمات التركيب والتشطيبات",
        "installation-and-finishing",
        "مقالات الدهان والأرضيات والجبس والتركيبات في قطر بعد المعاينة.",
    ),
    "land-scaping": (
        "خدمات تنسيق الحدائق",
        "land-scaping",
        "مقالات الحدائق والعشب والري في قطر بعد صور الحوش والتربة.",
    ),
    "moving-storing": (
        "خدمات النقل والتخزين",
        "moving-storing",
        "مقالات النقل والتغليف والتخزين في قطر: جرد وعنوانان ومدة مكتوبة.",
    ),
    "pool-services": (
        "خدمات المسابح",
        "pool-services",
        "مقالات إنشاء وصيانة وتنظيف المسابح في قطر حسب الحالة المكتوبة.",
    ),
    "building-services": (
        "خدمات المباني والمقاولات",
        "building-services",
        "مقالات الصيانة العامة والترميم والمقاولات في قطر بعد معاينة المبنى.",
    ),
    "service": (
        "الخدمات",
        "service",
        "تصنيف عام لمقالات ركن التطور في قطر التي لا تندرج تحت خدمة واحدة.",
    ),
}

CLUSTER_BY_PTYPE = {
    "cleaning": "cleaning",
    "chimney": "cleaning",
    "chamber": "cleaning",
    "postcon": "cleaning",
    "facade": "cleaning",
    "marble": "cleaning",
    "ceramic": "cleaning",
    "poolclean": "pool-services",
    "tankclean": "cleaning",
    "disinfect": "cleaning",
    "pest": "pest-control",
    "pest_cockroach": "pest-control",
    "pest_termite": "pest-control",
    "pest_bedbug": "pest-control",
    "pest_rodent": "pest-control",
    "pest_scorpion": "pest-control",
    "pest_agri": "pest-control",
    "birds": "pest-control",
    "leak_pipe": "leak-detection-and-insulation",
    "leak_water": "leak-detection-and-insulation",
    "poolleak": "leak-detection-and-insulation",
    "acleak": "leak-detection-and-insulation",
    "gasleak": "leak-detection-and-insulation",
    "insul_wallfoam": "leak-detection-and-insulation",
    "insul_roof": "leak-detection-and-insulation",
    "insul_tank": "leak-detection-and-insulation",
    "insul_bath": "leak-detection-and-insulation",
    "insul_kitchen": "leak-detection-and-insulation",
    "insul_thermal": "leak-detection-and-insulation",
    "insul_water": "leak-detection-and-insulation",
    "insul_foam": "leak-detection-and-insulation",
    "insul_sound": "leak-detection-and-insulation",
    "insul_moisture": "leak-detection-and-insulation",
    "insulation": "leak-detection-and-insulation",
    "ac": "ac-services",
    "duct": "ac-services",
    "coldroom": "ac-services",
    "sewer": "plumbing-services",
    "plumbing": "plumbing-services",
    "elec": "electrical-services",
    "fire": "electrical-services",
    "solar": "electrical-services",
    "appliance": "maintenance",
    "elevator": "maintenance",
    "garden": "land-scaping",
    "trees": "land-scaping",
    "outdoor": "land-scaping",
    "paint": "installation-and-finishing",
    "floor": "installation-and-finishing",
    "kitchen": "installation-and-finishing",
    "doors": "installation-and-finishing",
    "aluminum": "installation-and-finishing",
    "glass": "installation-and-finishing",
    "carpentry": "installation-and-finishing",
    "woodalt": "installation-and-finishing",
    "build": "building-services",
    "restore": "building-services",
    "inspect": "building-services",
    "pool": "pool-services",
    "move": "moving-storing",
    "general": "service",
}

# More specific first. (needles, slug, name, cluster)
LEAF_RULES: list[tuple[tuple[str, ...], str, str, str]] = [
    (("تنظيف شقق", "apartment-cleaning"), "apartment-cleaning", "تنظيف شقق", "cleaning"),
    (("تنظيف فلل", "villa-cleaning"), "villa-cleaning", "تنظيف فلل", "cleaning"),
    (("تنظيف منازل", "house-cleaning", "tnzyf-mnazl"), "house-cleaning", "تنظيف منازل", "cleaning"),
    (("تنظيف قصور", "palace-cleaning"), "palace-cleaning", "تنظيف قصور", "cleaning"),
    (("تنظيف مكاتب", "office-cleaning"), "office-cleaning", "تنظيف مكاتب", "cleaning"),
    (("تنظيف مجالس", "majlis-cleaning", "tnzyf-mjals"), "majlis-cleaning", "تنظيف مجالس", "cleaning"),
    (("تنظيف كنب", "sofa-cleaning", "tnzyf-knb"), "sofa-cleaning", "تنظيف كنب", "cleaning"),
    (("تنظيف سجاد", "carpet-cleaning", "tnzyf-sjad"), "carpet-cleaning", "تنظيف سجاد وموكيت", "cleaning"),
    (("تنظيف موكيت", "moquette-cleaning"), "moquette-cleaning", "تنظيف موكيت", "cleaning"),
    (("تنظيف ستائر", "curtain-cleaning", "tnzyf-stayr"), "curtain-cleaning", "تنظيف ستائر", "cleaning"),
    (("تنظيف مراتب", "mattress-cleaning", "tnzyf-mratb"), "mattress-cleaning", "تنظيف مراتب", "cleaning"),
    (("تنظيف مطابخ", "kitchen-cleaning"), "kitchen-cleaning", "تنظيف مطابخ", "cleaning"),
    (("تنظيف حمامات", "bathroom-cleaning"), "bathroom-cleaning", "تنظيف حمامات", "cleaning"),
    (("تنظيف خزانات مياه", "water-tank-cleaning", "خزانات مياه"), "water-tank-cleaning", "تنظيف خزانات مياه", "cleaning"),
    (("خزانات ديزل", "diesel-tank-cleaning"), "diesel-tank-cleaning", "تنظيف خزانات ديزل", "cleaning"),
    (("واجهات زجاج", "glass-facade-cleaning", "tnzyf-wajhat-zjajyh"), "glass-facade-cleaning", "تنظيف واجهات زجاجية", "cleaning"),
    (("واجهات حجر", "stone-facade-cleaning", "tnzyf-wajhat-hjryh"), "stone-facade-cleaning", "تنظيف واجهات حجرية", "cleaning"),
    (("جلي رخام", "marble-polishing", "jly-rkham"), "marble-polishing", "جلي رخام", "cleaning"),
    (("تلميع سيراميك", "tlmya-syramyk"), "ceramic-polishing", "تلميع سيراميك", "cleaning"),
    (("بعد التشطيب", "postcon", "bad-altshtyb"), "post-construction-cleaning", "تنظيف بعد التشطيب", "cleaning"),
    (("مداخن", "chimney-cleaning", "mdakhn"), "chimney-cleaning", "تنظيف مداخن وشفاطات", "cleaning"),
    (("غرف تفتيش", "ghrf-tftysh", "chamber"), "inspection-chamber-cleaning", "تنظيف غرف تفتيش", "cleaning"),
    (("عاملات", "balsaah", "hourly"), "hourly-cleaning", "عاملات تنظيف بالساعة", "cleaning"),
    (("تعقيم", "disinfect", "taqym", "ozone", "chlorine", "steam-disinfection"), "home-disinfection", "تعقيم منازل", "cleaning"),
    (("مستشفيات", "hospital-clinic-cleaning"), "hospital-clinic-cleaning", "تنظيف مستشفيات وعيادات", "cleaning"),
    (("مدارس", "school-nursery-cleaning"), "school-nursery-cleaning", "تنظيف مدارس وحضانات", "cleaning"),
    (("كراجات", "garage-cleaning"), "garage-cleaning", "تنظيف كراجات ومواقف", "cleaning"),
    (("محلات تجارية", "mall-cleaning"), "mall-cleaning", "تنظيف محلات ومولات", "cleaning"),
    (("خيام", "tnzyf-khyam"), "tent-cleaning", "تنظيف خيام وبيوت شعر", "cleaning"),
    (("تنظيف مسابح", "pool-cleaning", "tnzyf-msabh"), "pool-cleaning", "تنظيف مسابح", "pool-services"),
    (("صيانة مسابح", "pool-maintenance", "syanh-msabh"), "pool-maintenance", "صيانة مسابح", "pool-services"),
    (("إنشاء مسابح", "ansha-msabh", "pool construction"), "pool-construction", "إنشاء مسابح", "pool-services"),
    (("صراصير", "cockroach", "srasyr"), "cockroach-control", "مكافحة الصراصير", "pest-control"),
    (("النمل الأبيض", "termite", "الرمة", "الرّمة"), "termite-control", "مكافحة النمل الأبيض", "pest-control"),
    (("بق الفراش", "bed-bug", "bedbug"), "bed-bug-control", "مكافحة بق الفراش", "pest-control"),
    (("فئران", "rodent", "قوارض", "fyran"), "rodent-control", "مكافحة الفئران والقوارض", "pest-control"),
    (("عقارب", "scorpion", "aqarb"), "scorpion-control", "مكافحة العقارب", "pest-control"),
    (("أفاعي", "ثعابين", "snake"), "snake-control", "مكافحة الأفاعي والثعابين", "pest-control"),
    (("براغيث", "flea-control"), "flea-control", "مكافحة البراغيث", "pest-control"),
    (("بعوض", "mosquito"), "mosquito-fly-control", "مكافحة البعوض والذباب", "pest-control"),
    (("وزغ", "lizard"), "lizard-control", "مكافحة الوزغ", "pest-control"),
    (("نمل الأسود", "ant-control", "النمل الأحمر"), "ant-control", "مكافحة النمل", "pest-control"),
    (("حشرات طائرة", "flying-pest"), "flying-pest-control", "مكافحة الحشرات الطائرة", "pest-control"),
    (("حشرات زاحفة", "crawling-pest"), "crawling-pest-control", "مكافحة الحشرات الزاحفة", "pest-control"),
    (("حشرات زراعية", "zraayh", "agricultural"), "agricultural-pest-control", "مكافحة حشرات زراعية", "pest-control"),
    (("شبك طيور", "شبك طارد", "pigeon-net", "shbk-tywr"), "pigeon-net-installation", "تركيب شبك طارد للحمام", "pest-control"),
    (("طارد حمام", "مسامير", "pigeon-spikes", "tard-hmam"), "pigeon-spikes-installation", "تركيب طارد حمام", "pest-control"),
    (("مكافحة الطيور", "bird-control", "bird-sound"), "bird-control", "مكافحة الطيور", "pest-control"),
    (("مكافحة حشرات", "pest-control"), "pest-control-service", "مكافحة الحشرات", "pest-control"),
    (("تسربات المياه", "water-leak-detection", "كشف تسربات المياه"), "water-leak-detection", "كشف تسربات المياه", "leak-detection-and-insulation"),
    (("تسريبات مواسير", "water-pipe-leak"), "water-pipe-leak-detection", "كشف تسريبات مواسير المياه", "leak-detection-and-insulation"),
    (("تسربات الغاز", "gas-leak"), "gas-leak-detection", "كشف تسربات الغاز", "leak-detection-and-insulation"),
    (("تسربات التكييف", "ac-leak"), "ac-leak-detection", "كشف تسربات التكييف", "leak-detection-and-insulation"),
    (("تسربات المسابح", "pool-leak"), "pool-leak-detection", "كشف تسربات المسابح", "leak-detection-and-insulation"),
    (("عزل أسطح", "roof-insulation", "azl-asth"), "roof-insulation", "عزل أسطح", "leak-detection-and-insulation"),
    (("عزل خزانات", "tank-insulation", "azl-khzanat"), "tank-insulation", "عزل خزانات", "leak-detection-and-insulation"),
    (("عزل حمامات", "bathroom-insulation", "azl-hmamat"), "bathroom-insulation", "عزل حمامات", "leak-detection-and-insulation"),
    (("عزل مطابخ", "kitchen-insulation", "azl-mtabkh"), "kitchen-insulation", "عزل مطابخ", "leak-detection-and-insulation"),
    (("عزل حراري", "thermal-insulation", "azl-hrary"), "thermal-insulation", "عزل حراري", "leak-detection-and-insulation"),
    (("عزل مائي", "waterproofing", "azl-mayy"), "waterproofing", "عزل مائي", "leak-detection-and-insulation"),
    (("عزل فوم", "azl-fwm", "foam-insulation"), "foam-insulation", "عزل فوم", "leak-detection-and-insulation"),
    (("عزل صوتي", "soundproofing", "azl-swty"), "soundproofing", "عزل صوتي", "leak-detection-and-insulation"),
    (("معالجة الرطوبة", "humidity-treatment", "maaljh-alrtwbh", "damp"), "damp-mold-treatment", "معالجة الرطوبة والعفن", "leak-detection-and-insulation"),
    (("فوم للجدران", "فوم جدران", "wall-foam", "fwm-jdran"), "wall-foam-installation", "تركيب فوم جدران", "leak-detection-and-insulation"),
    (("تبطين", "tank-lining"), "water-tank-lining-maintenance", "تبطين وصيانة خزانات مياه", "leak-detection-and-insulation"),
    (("غسيل مكيفات", "ac-cleaning", "ghsyl-mkyfat", "غسيل وتنظيف مكيفات"), "ac-cleaning-washing", "غسيل وتنظيف مكيفات", "ac-services"),
    (("تعبئة غاز", "tabyh-ghaz", "فريون", "ac-freon"), "ac-freon-refill", "تعبئة غاز مكيفات", "ac-services"),
    (("دكت", "duct"), "ac-duct-cleaning", "تنظيف وصيانة دكتات المكيفات", "ac-services"),
    (("تكييف مركزي جديد", "new-central-ac"), "new-central-ac-installation", "تركيب تكييف مركزي جديد", "ac-services"),
    (("تكييف مركزي", "central-ac", "central-air"), "central-air-conditioning-maintenance", "صيانة تكييف مركزي", "ac-services"),
    (("مكيفات سبليت", "split-ac", "سبليت"), "split-air-conditioner-maintenance", "صيانة مكيفات سبليت", "ac-services"),
    (("تكييف نافذة", "window-ac"), "window-ac-installation", "تركيب مكيفات نافذة", "ac-services"),
    (("نقل وتركيب مكيفات", "ac-relocation"), "ac-relocation-installation", "نقل وتركيب مكيفات", "ac-services"),
    (("عقود صيانة تكييف", "ac-periodic"), "ac-periodic-maintenance", "عقود صيانة تكييف دورية", "ac-services"),
    (("قبل صيف", "before-summer"), "ac-maintenance-before-summer", "صيانة التكييف قبل الصيف", "ac-services"),
    (("فني تركيب وصيانة تكييف", "ac-tech", "ac-installation-and-maintenance-technician"), "ac-technician", "فني تركيب وصيانة تكييف", "ac-services"),
    (("تكييف طاقة شمسية", "solar-ac"), "solar-ac-installation", "تركيب تكييف طاقة شمسية", "ac-services"),
    (("غرف تبريد", "coldroom", "tbryd-wtjmyd"), "cold-room-maintenance", "صيانة غرف تبريد وتجميد", "ac-services"),
    (("كشف أعطال تبريد", "cooling-fault"), "cooling-fault-detection", "كشف أعطال تبريد", "ac-services"),
    (("ثلاجات وتبريد تجاري", "commercial-refrigeration"), "commercial-refrigeration-maintenance", "صيانة تبريد تجاري", "ac-services"),
    (("تسليك مجاري", "sewerage", "tslyk-mjary", "drain-unclogging"), "sewer-drainage", "تسليك المجاري", "plumbing-services"),
    (("شفط بيارات", "septic", "shft-byarat"), "sewer-pumping", "شفط بيارات", "plumbing-services"),
    (("سباك منازل", "home-plumber"), "plumber", "سباك منازل", "plumbing-services"),
    (("تأسيس سباكة", "tasys-sbakh"), "plumbing-founding", "تأسيس سباكة", "plumbing-services"),
    (("صيانة سباكة", "plumbing-maintenance", "syanh-sbakh"), "plumbing-maintenance", "صيانة سباكة", "plumbing-services"),
    (("سخانات مركزية", "central-heater"), "central-heater-maintenance", "تركيب وصيانة سخانات مركزية", "plumbing-services"),
    (("سخانات مياه", "water-heater", "skhanat-myah"), "water-heater-maintenance", "صيانة سخانات مياه", "plumbing-services"),
    (("مضخات مياه", "water-pump", "mdkhat-myah", "دينامو", "dynamo"), "water-pump-installation", "تركيب وصيانة مضخات مياه", "plumbing-services"),
    (("فلاتر مياه", "water-filters", "flatr-myah"), "water-filters", "تركيب فلاتر مياه", "plumbing-services"),
    (("محطات تحلية", "ro-plants", "thlyh"), "water-desalination-plants", "تركيب محطات تحلية", "plumbing-services"),
    (("أدوات صحية", "sanitary-fixtures"), "sanitary-fixtures-installation", "تركيب أدوات صحية", "plumbing-services"),
    (("مواسير صرف", "drainage-pipe"), "drainage-pipe-maintenance", "صيانة مواسير صرف صحي", "plumbing-services"),
    (("أعطال السباكة", "plumbing-fault"), "plumbing-fault-repair", "كشف وإصلاح أعطال السباكة", "plumbing-services"),
    (("تأسيس كهرباء", "tasys-khrba", "new-electrical", "تمديدات كهربائية"), "electrical-founding", "تأسيس كهرباء", "electrical-services"),
    (("صيانة كهرباء", "electrical-maintenance", "syanh-khrba"), "electrical-maintenance", "صيانة كهرباء", "electrical-services"),
    (("كهربائي طوارئ", "24h-emergency-electrician"), "emergency-electrician", "كهربائي طوارئ", "electrical-services"),
    (("كهربائي منازل", "home-electrician"), "home-electrician", "كهربائي منازل", "electrical-services"),
    (("لوحات كهرباء", "electric-panel"), "electric-panel-maintenance", "صيانة لوحات كهرباء", "electrical-services"),
    (("أعطال كهرباء", "electrical-fault"), "electrical-fault-detection", "كشف أعطال كهرباء", "electrical-services"),
    (("إنارة", "lighting-installation"), "lighting-installation", "تركيب إنارة داخلية وخارجية", "electrical-services"),
    (("صيانة كاميرات", "cctv-maintenance", "syanh-kamyrat"), "security-camera-maintenance", "صيانة كاميرات مراقبة", "electrical-services"),
    (("تركيب كاميرات", "cctv-tech", "trkyb-kamyrat", "cctv"), "security-camera-installation", "تركيب كاميرات مراقبة", "electrical-services"),
    (("انتركم", "intercom", "antrkm"), "intercom-installation", "تركيب انتركم", "electrical-services"),
    (("ستالايت", "satellite", "stalayt", "دش"), "satellite-installation", "تركيب ستالايت", "electrical-services"),
    (("أنظمة ذكية", "smart", "anzmh-dhkyh"), "smart-systems-installation", "تركيب أنظمة ذكية", "electrical-services"),
    (("إنذار حريق", "fire", "andhar-hryq"), "fire-alarm-installation", "تركيب أجهزة إنذار حريق", "electrical-services"),
    (("طاقة شمسية", "solar", "taqh-shmsyh"), "solar-systems-installation", "تركيب طاقة شمسية", "electrical-services"),
    (("صيانة ثلاجات", "fridge-maintenance", "syanh-thlajat"), "fridge-maintenance", "صيانة ثلاجات", "maintenance"),
    (("صيانة غسالات", "washer-maintenance", "syanh-ghsalat"), "washer-maintenance", "صيانة غسالات", "maintenance"),
    (("صيانة نشافات", "dryer-maintenance", "syanh-nshafat"), "dryer-maintenance", "صيانة نشافات", "maintenance"),
    (("صيانة أفران", "oven-maintenance", "syanh-afran"), "oven-maintenance", "صيانة أفران", "maintenance"),
    (("طباخات", "stove-maintenance", "tbakhat", "بوتاجاز"), "stove-maintenance", "صيانة طباخات", "maintenance"),
    (("ميكروويف", "microwave"), "microwave-maintenance", "صيانة ميكروويف", "maintenance"),
    (("الأجهزة الكهربائية", "appliance-maintenance"), "electrical-appliance-maintenance", "صيانة الأجهزة الكهربائية", "maintenance"),
    (("مصاعد", "elevator"), "elevator-maintenance", "صيانة مصاعد", "maintenance"),
    (("أبواب أوتوماتيكية", "automatic-doors"), "automatic-doors-maintenance", "صيانة أبواب أوتوماتيكية", "maintenance"),
    (("مكانس", "vacuum"), "vacuum-maintenance", "صيانة مكانس كهربائية", "maintenance"),
    (("مبردات مياه", "water-cooler"), "water-cooler-maintenance", "صيانة مبردات مياه", "maintenance"),
    (("شفاطات مطابخ", "kitchen-hoods"), "kitchen-hood-maintenance", "صيانة شفاطات مطابخ", "maintenance"),
    (("دهانات خارجية", "exterior-painting", "dhanat-kharjyh", "واجهات خارجية"), "exterior-painting", "دهانات خارجية", "installation-and-finishing"),
    (("دهانات داخلية", "interior-painting", "dhanat-dakhlyh"), "interior-painting", "دهانات داخلية", "installation-and-finishing"),
    (("دهان فلل", "villa-painting"), "villa-painting", "دهان فلل", "installation-and-finishing"),
    (("دهان شقق", "apartment-painting"), "apartment-painting", "دهان شقق", "installation-and-finishing"),
    (("دهان مكاتب", "office-painting"), "office-painting", "دهان مكاتب", "installation-and-finishing"),
    (("ورق جدران", "wallpaper", "wrq-jdran"), "wallpaper-installation", "تركيب ورق جدران", "installation-and-finishing"),
    (("جبس بورد", "gypsum", "jbs-bwrd"), "gypsum-board-installation", "تركيب جبس بورد", "installation-and-finishing"),
    (("أسقف مستعارة", "suspended-ceiling", "asqf-mstaarh"), "suspended-ceiling-installation", "تركيب أسقف مستعارة", "installation-and-finishing"),
    (("فورسيلنج", "false-ceiling"), "false-ceiling-installation", "تركيب أسقف جبسية", "installation-and-finishing"),
    (("سيراميك وبورسلين", "ceramic-porcelain", "syramyk-wbwrslyn"), "ceramic-porcelain-tile-installation", "تركيب سيراميك وبورسلين", "installation-and-finishing"),
    (("رخام وجرانيت", "marble-granite", "rkham-wjranyt"), "marble-granite-installation", "تركيب رخام وجرانيت", "installation-and-finishing"),
    (("باركيه", "parquet", "barkyh"), "parquet-wood-flooring-installation", "تركيب باركيه وأرضيات خشب", "installation-and-finishing"),
    (("انترلوك", "interlock", "antrlwk"), "interlock-installation", "تركيب انترلوك", "installation-and-finishing"),
    (("كربستون", "kerbstone", "krbstwn"), "kerbstone-installation", "تركيب كربستون", "installation-and-finishing"),
    (("إيبوكسي", "epoxy", "aybwksy"), "epoxy-flooring-installation", "تركيب أرضيات إيبوكسي", "installation-and-finishing"),
    (("فينيل", "vinyl"), "vinyl-flooring-installation", "تركيب أرضيات فينيل", "installation-and-finishing"),
    (("حجر طبيعي", "stone-installation", "تركيب حجر"), "natural-artificial-stone-installation", "تركيب حجر طبيعي وصناعي", "installation-and-finishing"),
    (("بلاستر", "plastering"), "plastering", "تركيب بلاستر", "installation-and-finishing"),
    (("طابوق", "brick", "brickwork", "bricklaying"), "bricklaying", "تركيب طابوق", "installation-and-finishing"),
    (("تركيب أبواب", "doors-installation", "trkyb-abwab"), "door-installation", "تركيب أبواب", "installation-and-finishing"),
    (("شبابيك", "windows-installation"), "window-installation", "تركيب شبابيك", "installation-and-finishing"),
    (("تركيب مطابخ", "kitchen-installation", "تفصيل مطابخ", "tfsyl-mtabkh"), "kitchen-installation", "تركيب مطابخ", "installation-and-finishing"),
    (("زجاج وألوميتال", "glass-alumetal"), "glass-aluminum-installation", "تركيب زجاج وألوميتال", "installation-and-finishing"),
    (("زجاج سيكوريت", "sykwryt"), "security-glass-installation", "تركيب زجاج سيكوريت", "installation-and-finishing"),
    (("ألومنيوم", "alwmnywm"), "aluminum-installation", "تركيب ألومنيوم", "installation-and-finishing"),
    (("فواصل زجاج", "glass-aluminium-partitions"), "glass-partitions-installation", "تركيب فواصل زجاجية", "installation-and-finishing"),
    (("بديل خشب", "bdyl-khshb", "woodalt"), "wood-alternative-installation", "تركيب بديل خشب", "installation-and-finishing"),
    (("بديل رخام", "bdyl-rkham"), "marble-alternative-installation", "تركيب بديل رخام", "installation-and-finishing"),
    (("ديكورات", "decor-design", "dykwrat"), "interior-decor", "تصميم وتنفيذ ديكورات", "installation-and-finishing"),
    (("نجار", "carpenter", "منجرة", "mnjrh"), "carpentry", "نجارة أثاث", "installation-and-finishing"),
    (("حداد", "blacksmith", "حدادة", "hdadh"), "steel-doors-windows", "حدادة أبواب ونوافذ", "installation-and-finishing"),
    (("عامل دهانات", "painter"), "painter", "عامل دهانات", "installation-and-finishing"),
    (("عشب صناعي", "artificial-grass", "artificial-turf", "ashb-snaay"), "artificial-turf-installation", "تركيب عشب صناعي", "land-scaping"),
    (("عشب جداري", "wall-grass", "grass-wall"), "wall-grass-installation", "تركيب عشب جداري", "land-scaping"),
    (("عشب طبيعي", "natural-grass", "zraah-ashb", "قص عشب"), "natural-grass-cutting", "زراعة وقص عشب طبيعي", "land-scaping"),
    (("تصميم حدائق", "tsmym-hdayq", "garden-design"), "garden-design", "تصميم حدائق", "land-scaping"),
    (("تنسيق حدائق", "tnsyq-hdayq", "landscaping"), "landscaping", "تنسيق حدائق", "land-scaping"),
    (("شبكات ري", "irrigation", "shbkat-ry"), "irrigation-system-installation", "تركيب شبكات ري", "land-scaping"),
    (("نوافير", "fountain", "nwafyr"), "wall-fountain-installation", "تركيب نوافير", "land-scaping"),
    (("شلالات", "waterfall", "shlalat"), "artificial-waterfall-installation", "تركيب شلالات اصطناعية", "land-scaping"),
    (("برجولات", "pergola", "brjwlat"), "pergola-installation", "تركيب برجولات", "land-scaping"),
    (("عرائش", "wooden-arbor"), "wooden-arbor-installation", "تركيب عرائش خشبية", "land-scaping"),
    (("جلسات حدائق", "garden-seating", "jlsat"), "garden-seating-area-creation", "إنشاء جلسات حدائق", "land-scaping"),
    (("ممرات حجرية", "stone-pathway", "stone-walkway"), "stone-walkway-creation", "إنشاء ممرات حجرية", "land-scaping"),
    (("مظلات", "awnings", "mzlat", "سواتر", "swatr"), "awnings-shades-installation", "تركيب مظلات وسواتر", "land-scaping"),
    (("نخيل", "palm", "tkryb-nkhyl", "زرع نخيل"), "palm-tree-planting", "زرع وتكريب نخيل", "land-scaping"),
    (("قص أشجار", "qs-ashjar", "trees"), "tree-trimming", "قص أشجار", "land-scaping"),
    (("حدائق أسطح", "roof-garden"), "rooftop-garden-design", "تصميم حدائق أسطح", "land-scaping"),
    (("حدائق داخلية", "indoor-garden"), "indoor-garden-design", "تصميم حدائق داخلية", "land-scaping"),
    (("تنظيف وتزيين الحدائق", "garden-cleaning"), "garden-cleaning-decoration", "تنظيف وتزيين الحدائق", "land-scaping"),
    (("نقل عفش", "nql-afsh", "furniture-moving-packaging"), "furniture-moving", "نقل عفش", "moving-storing"),
    (("نقل أثاث داخلي", "indoor-moving", "interior-furniture"), "indoor-moving", "نقل أثاث داخلي", "moving-storing"),
    (("نقل أثاث خارجي", "outdoor-moving", "outdoor-furniture-moving"), "outdoor-moving", "نقل أثاث خارجي", "moving-storing"),
    (("نقل أثاث", "nql-athath"), "furniture-moving", "نقل أثاث", "moving-storing"),
    (("تغليف أثاث", "tghlyf-athath", "furniture-packaging"), "furniture-packing", "تغليف أثاث", "moving-storing"),
    (("فك وتركيب", "fk-wtrkyb", "furniture-assembly"), "furniture-assembly", "فك وتركيب أثاث", "moving-storing"),
    (("تخزين أثاث", "tkhzyn-athath", "furniture-storage"), "furniture-storage", "تخزين أثاث", "moving-storing"),
    (("تخزين بضائع", "tkhzyn-bdaya"), "cargo-storage", "تخزين بضائع", "moving-storing"),
    (("نقل بيانو", "piano-moving"), "piano-moving", "نقل بيانو", "moving-storing"),
    (("شحن", "shipping", "freight", "parcel"), "shipping-services", "خدمات الشحن", "moving-storing"),
    (("صيانة عامة", "general-maintenance", "syanh-aamh"), "general-maintenance-ar", "صيانة عامة", "building-services"),
    (("صيانة مباني", "building-maintenance", "syanh-mbany"), "maintenance-bulding-ar", "صيانة مباني", "building-services"),
    (("ترميم منازل", "old-house", "trmym-mnazl"), "old-house-restoration", "ترميم منازل", "building-services"),
    (("ترميم مطابخ", "kitchen-renovation", "trmym-mtabkh"), "kitchen-renovations", "ترميم مطابخ", "building-services"),
    (("ترميم حمامات", "bathroom-renovation", "trmym-hmamat"), "bathroom-restoration", "ترميم حمامات", "building-services"),
    (("ترميم وصيانة مباني", "building-renovation"), "building-restoration-maintenance", "ترميم وصيانة مباني", "building-services"),
    (("تشطيب فلل", "tshtyb-fll"), "villa-finishing", "تشطيب فلل", "building-services"),
    (("تشطيب شقق", "tshtyb-shqq"), "apartment-finishing", "تشطيب شقق", "building-services"),
    (("مقاولات", "mqawlat"), "general-contracting", "مقاولات عامة", "building-services"),
    (("بناء ملاحق", "bna-mlahq", "annex"), "annex-building", "بناء ملاحق", "building-services"),
    (("بناء مجالس", "bna-mjals", "majlis-building"), "majlis-building", "بناء مجالس", "building-services"),
    (("بناء استراحات", "bna-astrahat"), "rest-house-building", "بناء استراحات", "building-services"),
    (("هدم", "hdm-mbany"), "building-demolition", "هدم مباني", "building-services"),
    (("فحص فلل", "villa-inspection", "fhs-mbany", "فحص مباني"), "pre-purchase-villa-building-inspection", "فحص فلل ومباني قبل الشراء", "building-services"),
    (("تشققات", "crack-repair"), "ceiling-wall-crack-repairs", "إصلاح تشققات الأسقف والجدران", "building-services"),
    (("كهرباء وسباكة لمبنى", "new-building-electrical-plumbing"), "new-building-mep", "تأسيس كهرباء وسباكة لمبنى جديد", "building-services"),
    (("شراء", "shra-", "used", "مستعمل", "سكراب"), "used-goods", "شراء مستعمل", "service"),
    (("استقدام", "recruitment"), "recruitment", "استقدام", "service"),
    (("دليل", "كيف تختار", "كيف تُحسب", "ماذا يتضمن", "guide", "neighborhoods"), "qatar-guides", "أدلة الخدمات المنزلية", "service"),
]


def detect_city(title: str, slug: str) -> tuple[str, str] | None:
    blob = f"{title} {slug}".lower()
    slug_l = (slug or "").lower()
    for city_slug, name, needles in CITIES:
        for n in needles:
            if n.startswith("-") and slug_l.endswith(n):
                return city_slug, name
            if not n.startswith("-") and n.lower() in blob:
                return city_slug, name
    return None


def _slugify(name: str) -> str:
    t = re.sub(r"[^\w\s-]", "", name, flags=re.U)
    t = re.sub(r"\s+", "-", t.strip()).lower()
    return t[:80] or "service-article"


def leaf_for(title: str, slug: str) -> tuple[str, str, str]:
    blob = f"{title} {slug}"
    blob_l = blob.lower()
    for needles, leaf_slug, leaf_name, cluster in LEAF_RULES:
        for n in needles:
            if n.isascii():
                if n.lower() in blob_l:
                    return leaf_slug, leaf_name, cluster
            elif n in blob:
                return leaf_slug, leaf_name, cluster
    ptype = classify(title, slug)
    cluster = CLUSTER_BY_PTYPE.get(ptype, "service")
    name = service_core(title) or title
    name = re.sub(r"^(شركة|فني|سباك|عامل)\s+", "", name).strip() or title
    leaf_slug = slug or _slugify(name)
    for suf, _, _ in CITIES:
        if leaf_slug.endswith("-" + suf):
            leaf_slug = leaf_slug[: -(len(suf) + 1)]
            break
    leaf_slug = re.sub(r"-in-qatar(?:-en)?$", "", leaf_slug)
    leaf_slug = re.sub(r"-fy-qtr(?:-\d+)?$", "", leaf_slug)
    if not re.match(r"^[a-z0-9-]+$", leaf_slug):
        leaf_slug = _slugify(name)
    return leaf_slug, name, cluster


def leaf_description(name: str) -> str:
    return f"{name} في قطر: مقالات هذه الخدمة لدى ركن التطور بعد المعاينة ونطاق مكتوب. واتساب للتنسيق."


def combo_slug(cluster: str, city: str) -> str:
    return f"{cluster}-in-{city}"


def terms_for(pid: int, title: str, slug: str) -> dict:
    city = detect_city(title, slug)
    leaf_slug, leaf_name, cluster = leaf_for(title, slug)
    cluster_name, cluster_slug, cluster_desc = CLUSTERS[cluster]
    cats = [
        {"slug": cluster_slug, "name": cluster_name, "parent": "", "description": cluster_desc},
        {
            "slug": leaf_slug,
            "name": leaf_name,
            "parent": cluster_slug,
            "description": leaf_description(leaf_name),
        },
    ]
    city_term = None
    if city:
        city_slug, city_name = city
        city_term = {"slug": city_slug, "name": city_name}
        combo = combo_slug(cluster_slug, city_slug)
        cats.append(
            {
                "slug": combo,
                "name": f"{cluster_name} في {city_name}",
                "parent": cluster_slug,
                "description": f"مقالات {cluster_name} في {city_name} ضمن تغطية ركن التطور في قطر.",
            }
        )
    out = {
        "id": pid,
        "city": city_term,
        "categories": cats,
        "cat_slugs": [c["slug"] for c in cats],
        "city_slug": city_term["slug"] if city_term else "",
        "locked": pid == LOCKED,
    }
    if pid == LOCKED:
        # Keep ranking post in leak categories; do not change its cities term.
        out["preserve_cities"] = True
        out["cat_slugs"] = ["water-leak-detection", "leak-detection-and-insulation"]
        out["categories"] = [
            {
                "slug": "leak-detection-and-insulation",
                "name": CLUSTERS["leak-detection-and-insulation"][0],
                "parent": "",
                "description": CLUSTERS["leak-detection-and-insulation"][2],
            },
            {
                "slug": "water-leak-detection",
                "name": "كشف تسربات المياه",
                "parent": "leak-detection-and-insulation",
                "description": leaf_description("كشف تسربات المياه"),
            },
        ]
    return out
