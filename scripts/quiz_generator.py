import os
import json
import hashlib
import random
from datetime import datetime

from pyq_database import PSC_PYQ, SSC_PYQ, RAIL_PYQ, POLICE_PYQ

# General fallback banks (used to top up any subject if exam-specific PYQs are exhausted)
HISTORY_FALLBACK = [
    ("Who founded the 'Brahmo Samaj' in 1828?", ["Raja Ram Mohan Roy", "Swami Vivekananda", "Ishwar Chandra Vidyasagar", "Dayananda Saraswati"], 0, "Raja Ram Mohan Roy founded the Brahmo Samaj in Calcutta in 1828."),
    ("In which year did the Battle of Plassey take place?", ["1757", "1764", "1773", "1857"], 0, "The Battle of Plassey was fought on 23 June 1757."),
    ("The 'Quit India Movement' was launched in which year?", ["1942", "1930", "1920", "1945"], 0, "Mahatma Gandhi launched the Quit India Movement on 8 August 1942."),
    ("Who wrote the famous book 'Anandamath'?", ["Bankim Chandra Chattopadhyay", "Rabindranath Tagore", "Sarat Chandra Chattopadhyay", "Dinabandhu Mitra"], 0, "Bankim Chandra Chattopadhyay wrote Anandamath (1882)."),
    ("Which Gupta ruler is known as the 'Napoleon of India'?", ["Samudragupta", "Chandragupta I", "Chandragupta II", "Skandagupta"], 0, "V.A. Smith called Samudragupta the 'Napoleon of India'."),
    ("Where did Gautama Buddha deliver his first sermon?", ["Sarnath", "Bodh Gaya", "Lumbini", "Kushinagar"], 0, "Buddha delivered his first sermon at Sarnath."),
    ("Who founded the 'Forward Bloc' in 1939?", ["Subhas Chandra Bose", "Jawaharlal Nehru", "Bhagat Singh", "Chittaranjan Das"], 0, "Subhas Chandra Bose founded the All India Forward Bloc in 1939."),
    ("The Permanent Settlement of Bengal (1793) was introduced by:", ["Lord Cornwallis", "Lord Dalhousie", "Lord Wellesley", "Robert Clive"], 0, "Lord Cornwallis introduced Permanent Settlement in 1793."),
    ("Who was the first woman President of the Indian National Congress?", ["Annie Besant", "Sarojini Naidu", "Sucheta Kripalani", "Vijaya Lakshmi Pandit"], 0, "Annie Besant became President of INC in 1917."),
    ("The Jallianwala Bagh massacre occurred on:", ["13 April 1919", "13 April 1920", "15 August 1919", "23 March 1931"], 0, "Occurred in Amritsar on 13 April 1919."),
    ("Who authored the 'Arthashastra'?", ["Kautilya (Chanakya)", "Megasthenes", "Kalhana", "Patanjali"], 0, "Kautilya authored the Arthashastra."),
    ("The 'Third Battle of Panipat' (1761) was fought between the Marathas and:", ["Ahmad Shah Abdali", "Babur", "Nadir Shah", "Akbar"], 0, "Ahmad Shah Abdali defeated the Marathas in 1761."),
]

GEOGRAPHY_FALLBACK = [
    ("Which river is known as the 'Sorrow of Bengal'?", ["Damodar", "Kosi", "Hooghly", "Teesta"], 0, "Damodar River was historically called Sorrow of Bengal."),
    ("Which state has the longest coastline in India?", ["Gujarat", "Andhra Pradesh", "Tamil Nadu", "Maharashtra"], 0, "Gujarat has the longest coastline (~1,600 km)."),
    ("Which pass connects Sikkim with Tibet (China)?", ["Nathu La", "Zoji La", "Rohtang Pass", "Shipki La"], 0, "Nathu La connects Sikkim with Tibet."),
    ("The Tropic of Cancer passes through how many Indian states?", ["8", "6", "7", "9"], 0, "Tropic of Cancer passes through 8 Indian states."),
    ("Which soil is most suitable for cotton cultivation in India?", ["Black Soil (Regur)", "Alluvial Soil", "Red Soil", "Laterite Soil"], 0, "Black Regur soil retains moisture well for cotton."),
    ("Hirakud Dam is built across which river?", ["Mahanadi", "Godavari", "Krishna", "Narmada"], 0, "Hirakud Dam in Odisha is across the Mahanadi River."),
    ("Which is the highest peak in India (under Indian administration)?", ["Kanchenjunga", "Nanda Devi", "Kamet", "Anamudi"], 0, "Kanchenjunga (8,586 m) in Sikkim."),
    ("Chilika Lake, India's largest brackish water lagoon, is in:", ["Odisha", "Andhra Pradesh", "West Bengal", "Kerala"], 0, "Chilika Lake is in Odisha."),
    ("Which river is known as 'Dakshin Ganga'?", ["Godavari", "Krishna", "Kaveri", "Mahanadi"], 0, "Godavari is the largest peninsular river."),
    ("Indian Standard Time (IST) is based on which longitude?", ["82°30' E", "75°30' E", "90°00' E", "80°00' E"], 0, "IST is based on 82.5° E longitude."),
    ("Which is the largest river island in the world, located in Assam?", ["Majuli", "Umananda", "Sagar", "Diu"], 0, "Majuli on the Brahmaputra is the world's largest river island."),
    ("Which wind system brings the majority of rainfall to India?", ["South-West Monsoon", "North-East Monsoon", "Western Disturbances", "Trade Winds"], 0, "South-West Monsoon brings ~75% of India's annual rainfall."),
]

GK_FALLBACK = [
    ("Which Article deals with 'Abolition of Untouchability'?", ["Article 17", "Article 14", "Article 19", "Article 21"], 0, "Article 17 abolishes untouchability."),
    ("Who is known as the 'Father of the Indian Constitution'?", ["Dr. B.R. Ambedkar", "Dr. Rajendra Prasad", "Jawaharlal Nehru", "B.N. Rau"], 0, "Dr. B.R. Ambedkar chaired the Drafting Committee."),
    ("Which Amendment lowered the voting age from 21 to 18 years?", ["61st Amendment", "42nd Amendment", "44th Amendment", "73rd Amendment"], 0, "The 61st Amendment Act, 1988 lowered voting age to 18."),
    ("The Panchayati Raj system was constitutionalized by which Amendment?", ["73rd Amendment", "74th Amendment", "42nd Amendment", "86th Amendment"], 0, "73rd Amendment Act, 1992."),
    ("Right to Education (Article 21A) covers children aged:", ["6 to 14 years", "5 to 12 years", "6 to 18 years", "3 to 14 years"], 0, "Added by the 86th Amendment Act, 2002."),
    ("In India, 'Money Bill' can only be introduced in:", ["Lok Sabha", "Rajya Sabha", "Either House", "Joint Sitting"], 0, "Under Article 109/110, Money Bills originate only in Lok Sabha."),
    ("Who is the ex-officio Chairman of the Rajya Sabha?", ["The Vice President of India", "The President of India", "The Prime Minister", "The Speaker"], 0, "Under Article 64, Vice President is ex-officio Chairman."),
    ("Which Article empowers the President to declare a National Emergency?", ["Article 352", "Article 356", "Article 360", "Article 370"], 0, "Article 352 deals with National Emergency."),
    ("Which body replaced the Planning Commission in India in 2015?", ["NITI Aayog", "Finance Commission", "SEBI", "NABARD"], 0, "NITI Aayog was formed on 1 January 2015."),
    ("Which writ protects personal liberty against illegal detention?", ["Habeas Corpus", "Mandamus", "Certiorari", "Quo Warranto"], 0, "Habeas Corpus orders production of a detained person."),
    ("Which Constitutional Amendment is known as the 'Mini Constitution'?", ["42nd Amendment", "44th Amendment", "73rd Amendment", "1st Amendment"], 0, "42nd Amendment Act (1976)."),
    ("Which schedule lists the 22 recognized languages of India?", ["8th Schedule", "7th Schedule", "10th Schedule", "12th Schedule"], 0, "Eighth Schedule lists 22 official languages."),
]

SCIENCE_FALLBACK = [
    ("What is the SI unit of Electric Current?", ["Ampere", "Volt", "Ohm", "Watt"], 0, "Ampere (A) is the SI unit of electric current."),
    ("Which vitamin is essential for blood clotting?", ["Vitamin K", "Vitamin C", "Vitamin D", "Vitamin A"], 0, "Vitamin K helps produce prothrombin for clotting."),
    ("Which organelle is called the 'Powerhouse of the Cell'?", ["Mitochondria", "Nucleus", "Ribosome", "Golgi Body"], 0, "Mitochondria generate ATP."),
    ("Which lens is used to correct Myopia (short-sightedness)?", ["Concave Lens", "Convex Lens", "Cylindrical Lens", "Bifocal Lens"], 0, "A diverging concave lens corrects myopia."),
    ("Brass is an alloy of:", ["Copper and Zinc", "Copper and Tin", "Iron and Carbon", "Lead and Tin"], 0, "Brass is made of Copper and Zinc."),
    ("Which gland is known as the 'Master Gland'?", ["Pituitary Gland", "Thyroid Gland", "Adrenal Gland", "Pancreas"], 0, "Pituitary gland regulates other endocrine glands."),
    ("Which organ produces Insulin?", ["Pancreas", "Liver", "Kidney", "Spleen"], 0, "Beta cells in the pancreas produce insulin."),
    ("What is the chemical formula of Baking Soda?", ["NaHCO3", "Na2CO3", "NaOH", "CaOCl2"], 0, "Sodium Bicarbonate (NaHCO3)."),
    ("Bronze is an alloy of:", ["Copper and Tin", "Copper and Zinc", "Iron and Chromium", "Tin and Lead"], 0, "Bronze is an alloy of Copper and Tin."),
    ("Which mirror is used as a rear-view mirror in vehicles?", ["Convex Mirror", "Concave Mirror", "Plane Mirror", "Parabolic Mirror"], 0, "Convex mirrors give a wider field of view."),
    ("What is the unit of Electrical Resistance?", ["Ohm", "Ampere", "Volt", "Farad"], 0, "Electrical resistance is measured in Ohms."),
    ("Which blood vessel carries oxygenated blood from lungs to heart?", ["Pulmonary Vein", "Pulmonary Artery", "Vena Cava", "Aorta"], 0, "Pulmonary veins carry oxygenated blood to the left atrium."),
]


def _q_hash(q_text):
    return hashlib.md5(q_text.strip().lower().encode("utf-8")).hexdigest()[:12]


def load_quiz_history(history_path):
    if os.path.exists(history_path):
        try:
            with open(history_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"dates": {}, "used_by_subject": {}}


def save_quiz_history(history_path, history):
    os.makedirs(os.path.dirname(history_path), exist_ok=True)
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def _make_math_options(correct_val, rng, unit="", is_float=False):
    options = [correct_val]
    offsets = [-8, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, -10]
    rng.shuffle(offsets)
    for off in offsets:
        cand = round(correct_val + off, 2) if is_float else correct_val + off
        if cand > 0 and cand not in options:
            options.append(cand)
        if len(options) == 4:
            break
    while len(options) < 4:
        cand = correct_val + len(options) * 4 + 1
        if cand not in options:
            options.append(cand)

    rng.shuffle(options)
    ans_idx = options.index(correct_val)
    formatted = [f"{o}{unit}" for o in options]
    return formatted, ans_idx


def _generate_hard_math(template_idx, rng):
    """Harder exam-level math templates (PSC / SSC CGL / RRB NTPC / Police SI level)."""
    if template_idx == 0:
        # Compound Interest vs Simple Interest difference for 2 years: Diff = P * (R/100)^2
        r = rng.choice([5, 10, 20])
        mult = rng.choice([4, 5, 8, 10, 12, 15, 20])
        p = mult * (10000 // (r * r))
        diff = (p * r * r) // 10000
        opts, idx = _make_math_options(diff, rng, unit=" Rs")
        return ("Mathematics", f"Find the difference between Compound Interest and Simple Interest on Rs {p} at {r}% per annum for 2 years.", opts, idx, f"2-year CI - SI = P × (R/100)² = {p} × ({r}/100)² = Rs {diff}.")

    if template_idx == 1:
        # Train crossing a bridge/platform
        speed_kmh = rng.choice([36, 54, 72, 90, 108])
        speed_ms = (speed_kmh * 5) // 18
        train_len = rng.choice([120, 150, 180, 200, 240])
        bridge_len = rng.choice([180, 200, 250, 300, 360])
        if (train_len + bridge_len) % speed_ms != 0:
            bridge_len = speed_ms * rng.randint(12, 24) - train_len
        time_sec = (train_len + bridge_len) // speed_ms
        opts, idx = _make_math_options(time_sec, rng, unit=" sec")
        return ("Mathematics", f"A {train_len} m long train running at {speed_kmh} km/hr crosses a {bridge_len} m long bridge. How much time will it take?", opts, idx, f"Speed = {speed_kmh}×5/18 = {speed_ms} m/s. Total distance = {train_len}+{bridge_len} = {train_len+bridge_len} m. Time = {time_sec} sec.")

    if template_idx == 2:
        # Boat & Stream
        still = rng.choice([10, 12, 14, 15, 18, 20])
        stream = rng.choice([2, 3, 4, 5])
        up_speed = still - stream
        hrs = rng.choice([2, 3, 4, 5])
        dist = up_speed * hrs
        opts, idx = _make_math_options(dist, rng, unit=" km")
        return ("Mathematics", f"A boat's speed in still water is {still} km/hr and the stream's speed is {stream} km/hr. How far will it travel upstream in {hrs} hours?", opts, idx, f"Upstream speed = {still} - {stream} = {up_speed} km/hr. Distance = {up_speed} × {hrs} = {dist} km.")

    if template_idx == 3:
        # Pipes & Cisterns (1 fills, 1 empties)
        pairs = [(10, 15, 30), (12, 20, 30), (15, 30, 30), (10, 20, 20), (12, 24, 24), (20, 30, 60)]
        a, b, ans = rng.choice(pairs)
        opts, idx = _make_math_options(ans, rng, unit=" hrs")
        return ("Mathematics", f"Pipe A can fill a tank in {a} hours and Pipe B can empty it in {b} hours. If both pipes are opened together, in how many hours will the tank be filled?", opts, idx, f"Net rate = 1/{a} - 1/{b} = ({b}-{a})/({a*b}) = 1/{ans} per hour -> {ans} hours.")

    if template_idx == 4:
        # Successive Discounts
        d1, d2 = rng.choice([(10, 20), (20, 25), (10, 30), (20, 30), (15, 20), (25, 20)])
        eq = d1 + d2 - (d1 * d2) / 100
        is_f = eq != int(eq)
        eq_val = round(eq, 2) if is_f else int(eq)
        opts, idx = _make_math_options(eq_val, rng, unit="%", is_float=is_f)
        return ("Mathematics", f"Two successive discounts of {d1}% and {d2}% are equivalent to a single discount of:", opts, idx, f"Equivalent discount = {d1} + {d2} - ({d1}×{d2})/100 = {eq_val}%.")

    if template_idx == 5:
        # Algebra: x + 1/x = k => x^2 + 1/x^2
        k = rng.randint(4, 14)
        ans = k * k - 2
        opts, idx = _make_math_options(ans, rng)
        return ("Mathematics", f"If x + (1/x) = {k}, find the value of x² + (1/x²).", opts, idx, f"x² + 1/x² = k² - 2 = {k}² - 2 = {ans}.")

    if template_idx == 6:
        # Marked Price & Discount -> Profit %
        cp = rng.choice([400, 500, 600, 800, 1000])
        markup = rng.choice([25, 40, 50, 60])
        mp = cp + (cp * markup) // 100
        disc = rng.choice([10, 20, 25])
        sp = mp - (mp * disc) // 100
        profit_pct = ((sp - cp) * 100) // cp
        if profit_pct <= 0:
            profit_pct = 8
            sp = cp + (cp * 8) // 100
            mp = (sp * 100) // (100 - disc)
        opts, idx = _make_math_options(profit_pct, rng, unit="%")
        return ("Mathematics", f"A shopkeeper marks an article at Rs {mp} (cost price Rs {cp}) and gives a discount of {disc}%. Find his profit percentage.", opts, idx, f"SP = {mp} × (100-{disc})/100 = Rs {sp}. Profit% = (({sp}-{cp})/{cp})×100 = {profit_pct}%.")

    if template_idx == 7:
        # Age ratio problem
        k = rng.choice([3, 4, 5, 6])
        r1, r2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5)])
        a_now = r1 * k
        b_now = r2 * k
        yrs = rng.choice([4, 5, 6, 8])
        sum_future = a_now + b_now + 2 * yrs
        opts, idx = _make_math_options(a_now, rng, unit=" yrs")
        return ("Mathematics", f"The present ages of A and B are in the ratio {r1}:{r2}. After {yrs} years, the sum of their ages will be {sum_future} years. What is A's present age?", opts, idx, f"({r1}x + {yrs}) + ({r2}x + {yrs}) = {sum_future} => {r1+r2}x = {sum_future - 2*yrs} => x = {k}. A's age = {a_now} yrs.")

    if template_idx == 8:
        # HCF * LCM = a * b
        hcf = rng.choice([6, 8, 9, 12, 15, 18])
        m1, m2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (5, 7)])
        a = hcf * m1
        b = hcf * m2
        lcm = hcf * m1 * m2
        opts, idx = _make_math_options(b, rng)
        return ("Mathematics", f"The HCF and LCM of two numbers are {hcf} and {lcm} respectively. If one number is {a}, find the other number.", opts, idx, f"Other number = (HCF × LCM) / First number = ({hcf} × {lcm}) / {a} = {b}.")

    if template_idx == 9:
        # Price increase -> consumption reduction %
        inc = rng.choice([20, 25, 50, 60])
        red = round((inc / (100 + inc)) * 100, 2)
        is_f = red != int(red)
        red_val = red if is_f else int(red)
        opts, idx = _make_math_options(red_val, rng, unit="%", is_float=is_f)
        return ("Mathematics", f"If the price of sugar increases by {inc}%, by what percentage must a family reduce its consumption so that expenditure remains unchanged?", opts, idx, f"Reduction % = [{inc} / (100 + {inc})] × 100 = {red_val}%.")

    # Template 10: Average speed for equal distances: 2xy/(x+y)
    s1, s2 = rng.choice([(20, 30), (30, 60), (40, 60), (20, 60), (15, 30)])
    avg_s = (2 * s1 * s2) // (s1 + s2)
    opts, idx = _make_math_options(avg_s, rng, unit=" km/hr")
    return ("Mathematics", f"A car travels from A to B at {s1} km/hr and returns from B to A at {s2} km/hr. Find the average speed for the whole journey.", opts, idx, f"Average Speed = (2 × {s1} × {s2}) / ({s1} + {s2}) = {avg_s} km/hr.")


def generate_math_set(rng, used_hashes, count=10):
    questions = []
    templates = list(range(11))
    rng.shuffle(templates)
    for t_idx in templates[:count]:
        for _ in range(30):
            subj, q_text, opts, ans_idx, exp = _generate_hard_math(t_idx, rng)
            qh = _q_hash(q_text)
            if qh not in used_hashes:
                used_hashes.add(qh)
                questions.append({"subject": subj, "question": q_text, "options": opts, "answer": ans_idx, "explanation": exp})
                break
        else:
            questions.append({"subject": subj, "question": q_text, "options": opts, "answer": ans_idx, "explanation": exp})
    return questions[:count]


def _pick_exam_subject_questions(exam_pool, fallback_pool, subject, rng, used_hashes, last_day_hashes, count=10):
    """Picks `count` unseen hard questions for `subject`, preferring exam-specific PYQs first."""
    exam_subj = [item for item in exam_pool if item[0] == subject]
    unseen_exam = [item for item in exam_subj if _q_hash(item[1]) not in used_hashes]

    if len(unseen_exam) < count:
        # Top up with unseen fallback questions from the same subject
        fb_formatted = [(subject, q, opts, ans, exp) for (q, opts, ans, exp) in fallback_pool]
        unseen_fb = [item for item in fb_formatted if _q_hash(item[1]) not in used_hashes and item[1] not in [x[1] for x in unseen_exam]]
        rng.shuffle(unseen_fb)
        combined = unseen_exam + unseen_fb
    else:
        combined = unseen_exam

    if len(combined) < count:
        # Reset this subject's used hashes (excluding yesterday's)
        for item in exam_subj + [(subject, q, opts, ans, exp) for (q, opts, ans, exp) in fallback_pool]:
            h = _q_hash(item[1])
            if h not in last_day_hashes:
                used_hashes.discard(h)
        unseen_exam = [item for item in exam_subj if _q_hash(item[1]) not in used_hashes]
        fb_formatted = [(subject, q, opts, ans, exp) for (q, opts, ans, exp) in fallback_pool]
        unseen_fb = [item for item in fb_formatted if _q_hash(item[1]) not in used_hashes and item[1] not in [x[1] for x in unseen_exam]]
        combined = unseen_exam + unseen_fb

    rng.shuffle(combined)
    chosen = combined[:count]

    # Guarantee exact `count` questions even if a small exam pool + yesterday exclusion was < count
    if len(chosen) < count:
        chosen_texts = {item[1] for item in chosen}
        extra_pool = [
            item for item in (exam_subj + [(subject, q, opts, ans, exp) for (q, opts, ans, exp) in fallback_pool])
            if item[1] not in chosen_texts
        ]
        rng.shuffle(extra_pool)
        chosen.extend(extra_pool[: count - len(chosen)])

    selected = []
    for subj, q_text, opts, ans_idx, exp in chosen:
        used_hashes.add(_q_hash(q_text))
        indexed = list(enumerate(opts))
        rng.shuffle(indexed)
        new_opts = [o for _, o in indexed]
        new_ans = [i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx][0]
        selected.append({
            "subject": subj,
            "question": q_text,
            "options": new_opts,
            "answer": new_ans,
            "explanation": exp
        })
    return selected


def _build_50_for_exam(exam_key, exam_pool, rng, used_by_subj, last_day_hashes):
    questions = []
    math_key = f"{exam_key}_Mathematics"
    math_used = set(used_by_subj.get(math_key, []))
    questions.extend(generate_math_set(rng, math_used, 10))
    used_by_subj[math_key] = list(math_used)[-200:]

    for subj, fb_pool in [
        ("History", HISTORY_FALLBACK),
        ("Geography", GEOGRAPHY_FALLBACK),
        ("GK & Polity", GK_FALLBACK),
        ("General Science", SCIENCE_FALLBACK),
    ]:
        s_key = f"{exam_key}_{subj}"
        s_used = set(used_by_subj.get(s_key, []))
        questions.extend(_pick_exam_subject_questions(exam_pool, fb_pool, subj, rng, s_used, last_day_hashes, 10))
        used_by_subj[s_key] = list(s_used)

    for idx, q in enumerate(questions, start=1):
        q["id"] = idx
    return questions


def _archive_quiz(base_dir, quiz_data):
    """Saves an immutable archived copy of the daily quiz and updates quiz_archive/index.json."""
    archive_dir = os.path.join(base_dir, "assets", "data", "quiz_archive")
    os.makedirs(archive_dir, exist_ok=True)
    date_str = quiz_data.get("date")
    if not date_str:
        return

    arch_file = os.path.join(archive_dir, f"{date_str}.json")
    with open(arch_file, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

    entries = []
    for fname in sorted(os.listdir(archive_dir), reverse=True):
        if not fname.endswith(".json") or fname == "index.json":
            continue
        fpath = os.path.join(archive_dir, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                qd = json.load(f)
            entries.append({
                "date": qd.get("date", fname[:-5]),
                "display_date": qd.get("display_date", fname[:-5]),
                "file": f"/assets/data/quiz_archive/{fname}"
            })
        except Exception:
            pass

    index_path = os.path.join(archive_dir, "index.json")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump({"archives": entries}, f, indent=2, ensure_ascii=False)
    print(f"[Quiz] Archived {date_str} ({len(entries)} total archived quizzes in index.json)")


def generate_daily_quiz(output_path=None, target_date=None):
    """
    Generates multi-exam (All Mixed, WBPSC, SSC, Railway, Police) 50-MCQ sets
    with harder PYQ-level questions and non-repetitive daily tracking.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    history_path = os.path.join(base_dir, "scripts", "quiz_history.json")
    history = load_quiz_history(history_path)

    dt = datetime.strptime(target_date, "%Y-%m-%d") if target_date else datetime.now()
    today_str = dt.strftime("%Y-%m-%d")
    display_date = dt.strftime("%d %b %Y")
    rng = random.Random(today_str)

    if not output_path:
        output_path = os.path.join(base_dir, "assets", "data", "daily_quiz.json")

    if today_str in history.get("dates", {}) and os.path.exists(output_path):
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("date") == today_str and "exams" in existing and all(len(v.get("questions", [])) == 50 for v in existing["exams"].values()):
                print(f"[Quiz] Multi-exam non-repetitive 50 MCQs for {today_str} already exist.")
                _archive_quiz(base_dir, existing)
                return output_path
        except Exception:
            pass

    used_by_subj = history.setdefault("used_by_subject", {})
    sorted_dates = sorted(history.get("dates", {}).keys())
    last_day_hashes = set(history["dates"][sorted_dates[-1]]) if sorted_dates else set()

    all_mixed_pool = PSC_PYQ + SSC_PYQ + RAIL_PYQ + POLICE_PYQ
    exams = {
        "all": {
            "label": "All Exams Mixed (PSC • SSC • Rail • Police)",
            "questions": _build_50_for_exam("all", all_mixed_pool, rng, used_by_subj, last_day_hashes)
        },
        "psc": {
            "label": "WBPSC / State PSC Level",
            "questions": _build_50_for_exam("psc", PSC_PYQ, rng, used_by_subj, last_day_hashes)
        },
        "ssc": {
            "label": "SSC (CGL / CHSL / MTS) Level",
            "questions": _build_50_for_exam("ssc", SSC_PYQ, rng, used_by_subj, last_day_hashes)
        },
        "rail": {
            "label": "Railway (RRB NTPC / Group D) Level",
            "questions": _build_50_for_exam("rail", RAIL_PYQ, rng, used_by_subj, last_day_hashes)
        },
        "police": {
            "label": "Police / WBP / Defence Level",
            "questions": _build_50_for_exam("police", POLICE_PYQ, rng, used_by_subj, last_day_hashes)
        }
    }

    today_hashes = []
    for ex_data in exams.values():
        for q in ex_data["questions"]:
            today_hashes.append(_q_hash(q["question"]))
    history.setdefault("dates", {})[today_str] = list(set(today_hashes))

    quiz_data = {
        "date": today_str,
        "display_date": display_date,
        "title": f"Daily 50-MCQ Govt Exam Mock Test ({display_date})",
        "exam_level": "PSC / SSC / Railway / Police (PYQ Hard Level)",
        "total_questions": 50,
        "subjects": ["Mathematics", "History", "Geography", "GK & Polity", "General Science"],
        "exams": exams,
        "questions": exams["all"]["questions"]
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

    _archive_quiz(base_dir, quiz_data)
    save_quiz_history(history_path, history)
    print(f"[Quiz] Generated 5 multi-exam 50-MCQ sets (250 hard PYQ MCQs) for {today_str} -> {output_path}")
    return output_path


if __name__ == "__main__":
    generate_daily_quiz()
