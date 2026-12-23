import os
import json
import hashlib
import random
from datetime import datetime

from pyq_database import PSC_PYQ, SSC_PYQ, RAIL_PYQ, POLICE_PYQ, ENGLISH_PYQ, REASONING_PYQ

# General fallback banks (used to top up General Studies / General Awareness)
HISTORY_FALLBACK = [
    ("History", "Who founded the 'Brahmo Samaj' in 1828?", ["Raja Ram Mohan Roy", "Swami Vivekananda", "Ishwar Chandra Vidyasagar", "Dayananda Saraswati"], 0, "Raja Ram Mohan Roy founded the Brahmo Samaj in Calcutta in 1828."),
    ("History", "In which year did the Battle of Plassey take place?", ["1757", "1764", "1773", "1857"], 0, "The Battle of Plassey was fought on 23 June 1757."),
    ("History", "The 'Quit India Movement' was launched in which year?", ["1942", "1930", "1920", "1945"], 0, "Mahatma Gandhi launched the Quit India Movement on 8 August 1942."),
    ("History", "Who wrote the famous book 'Anandamath'?", ["Bankim Chandra Chattopadhyay", "Rabindranath Tagore", "Sarat Chandra Chattopadhyay", "Dinabandhu Mitra"], 0, "Bankim Chandra Chattopadhyay wrote Anandamath (1882)."),
    ("History", "Which Gupta ruler is known as the 'Napoleon of India'?", ["Samudragupta", "Chandragupta I", "Chandragupta II", "Skandagupta"], 0, "V.A. Smith called Samudragupta the 'Napoleon of India'."),
    ("History", "Where did Gautama Buddha deliver his first sermon?", ["Sarnath", "Bodh Gaya", "Lumbini", "Kushinagar"], 0, "Buddha delivered his first sermon at Sarnath."),
    ("History", "Who founded the 'Forward Bloc' in 1939?", ["Subhas Chandra Bose", "Jawaharlal Nehru", "Bhagat Singh", "Chittaranjan Das"], 0, "Subhas Chandra Bose founded the All India Forward Bloc in 1939."),
    ("History", "The Permanent Settlement of Bengal (1793) was introduced by:", ["Lord Cornwallis", "Lord Dalhousie", "Lord Wellesley", "Robert Clive"], 0, "Lord Cornwallis introduced Permanent Settlement in 1793."),
    ("History", "Who was the first woman President of the Indian National Congress?", ["Annie Besant", "Sarojini Naidu", "Sucheta Kripalani", "Vijaya Lakshmi Pandit"], 0, "Annie Besant became President of INC in 1917."),
    ("History", "The Jallianwala Bagh massacre occurred on:", ["13 April 1919", "13 April 1920", "15 August 1919", "23 March 1931"], 0, "Occurred in Amritsar on 13 April 1919."),
    ("History", "Who authored the 'Arthashastra'?", ["Kautilya (Chanakya)", "Megasthenes", "Kalhana", "Patanjali"], 0, "Kautilya authored the Arthashastra."),
    ("History", "The 'Third Battle of Panipat' (1761) was fought between the Marathas and:", ["Ahmad Shah Abdali", "Babur", "Nadir Shah", "Akbar"], 0, "Ahmad Shah Abdali defeated the Marathas in 1761."),
]

GEOGRAPHY_FALLBACK = [
    ("Geography", "Which river is known as the 'Sorrow of Bengal'?", ["Damodar", "Kosi", "Hooghly", "Teesta"], 0, "Damodar River was historically called Sorrow of Bengal."),
    ("Geography", "Which state has the longest coastline in India?", ["Gujarat", "Andhra Pradesh", "Tamil Nadu", "Maharashtra"], 0, "Gujarat has the longest coastline (~1,600 km)."),
    ("Geography", "Which pass connects Sikkim with Tibet (China)?", ["Nathu La", "Zoji La", "Rohtang Pass", "Shipki La"], 0, "Nathu La connects Sikkim with Tibet."),
    ("Geography", "The Tropic of Cancer passes through how many Indian states?", ["8", "6", "7", "9"], 0, "Tropic of Cancer passes through 8 Indian states."),
    ("Geography", "Which soil is most suitable for cotton cultivation in India?", ["Black Soil (Regur)", "Alluvial Soil", "Red Soil", "Laterite Soil"], 0, "Black Regur soil retains moisture well for cotton."),
    ("Geography", "Hirakud Dam is built across which river?", ["Mahanadi", "Godavari", "Krishna", "Narmada"], 0, "Hirakud Dam in Odisha is across the Mahanadi River."),
    ("Geography", "Which is the highest peak in India (under Indian administration)?", ["Kanchenjunga", "Nanda Devi", "Kamet", "Anamudi"], 0, "Kanchenjunga (8,586 m) in Sikkim."),
    ("Geography", "Chilika Lake, India's largest brackish water lagoon, is in:", ["Odisha", "Andhra Pradesh", "West Bengal", "Kerala"], 0, "Chilika Lake is in Odisha."),
    ("Geography", "Which river is known as 'Dakshin Ganga'?", ["Godavari", "Krishna", "Kaveri", "Mahanadi"], 0, "Godavari is the largest peninsular river."),
    ("Geography", "Indian Standard Time (IST) is based on which longitude?", ["82°30' E", "75°30' E", "90°00' E", "80°00' E"], 0, "IST is based on 82.5° E longitude."),
    ("Geography", "Which is the largest river island in the world, located in Assam?", ["Majuli", "Umananda", "Sagar", "Diu"], 0, "Majuli on the Brahmaputra is the world's largest river island."),
    ("Geography", "Which wind system brings the majority of rainfall to India?", ["South-West Monsoon", "North-East Monsoon", "Western Disturbances", "Trade Winds"], 0, "South-West Monsoon brings ~75% of India's annual rainfall."),
]

GK_FALLBACK = [
    ("GK & Polity", "Which Article deals with 'Abolition of Untouchability'?", ["Article 17", "Article 14", "Article 19", "Article 21"], 0, "Article 17 abolishes untouchability."),
    ("GK & Polity", "Who is known as the 'Father of the Indian Constitution'?", ["Dr. B.R. Ambedkar", "Dr. Rajendra Prasad", "Jawaharlal Nehru", "B.N. Rau"], 0, "Dr. B.R. Ambedkar chaired the Drafting Committee."),
    ("GK & Polity", "Which Amendment lowered the voting age from 21 to 18 years?", ["61st Amendment", "42nd Amendment", "44th Amendment", "73rd Amendment"], 0, "The 61st Amendment Act, 1988 lowered voting age to 18."),
    ("GK & Polity", "The Panchayati Raj system was constitutionalized by which Amendment?", ["73rd Amendment", "74th Amendment", "42nd Amendment", "86th Amendment"], 0, "73rd Amendment Act, 1992."),
    ("GK & Polity", "Right to Education (Article 21A) covers children aged:", ["6 to 14 years", "5 to 12 years", "6 to 18 years", "3 to 14 years"], 0, "Added by the 86th Amendment Act, 2002."),
    ("GK & Polity", "In India, 'Money Bill' can only be introduced in:", ["Lok Sabha", "Rajya Sabha", "Either House", "Joint Sitting"], 0, "Under Article 109/110, Money Bills originate only in Lok Sabha."),
    ("GK & Polity", "Who is the ex-officio Chairman of the Rajya Sabha?", ["The Vice President of India", "The President of India", "The Prime Minister", "The Speaker"], 0, "Under Article 64, Vice President is ex-officio Chairman."),
    ("GK & Polity", "Which Article empowers the President to declare a National Emergency?", ["Article 352", "Article 356", "Article 360", "Article 370"], 0, "Article 352 deals with National Emergency."),
    ("GK & Polity", "Which body replaced the Planning Commission in India in 2015?", ["NITI Aayog", "Finance Commission", "SEBI", "NABARD"], 0, "NITI Aayog was formed on 1 January 2015."),
    ("GK & Polity", "Which writ protects personal liberty against illegal detention?", ["Habeas Corpus", "Mandamus", "Certiorari", "Quo Warranto"], 0, "Habeas Corpus orders production of a detained person."),
    ("GK & Polity", "Which Constitutional Amendment is known as the 'Mini Constitution'?", ["42nd Amendment", "44th Amendment", "73rd Amendment", "1st Amendment"], 0, "42nd Amendment Act (1976)."),
    ("GK & Polity", "Which schedule lists the 22 recognized languages of India?", ["8th Schedule", "7th Schedule", "10th Schedule", "12th Schedule"], 0, "Eighth Schedule lists 22 official languages."),
]

SCIENCE_FALLBACK = [
    ("General Science", "What is the SI unit of Electric Current?", ["Ampere", "Volt", "Ohm", "Watt"], 0, "Ampere (A) is the SI unit of electric current."),
    ("General Science", "Which vitamin is essential for blood clotting?", ["Vitamin K", "Vitamin C", "Vitamin D", "Vitamin A"], 0, "Vitamin K helps produce prothrombin for clotting."),
    ("General Science", "Which organelle is called the 'Powerhouse of the Cell'?", ["Mitochondria", "Nucleus", "Ribosome", "Golgi Body"], 0, "Mitochondria generate ATP."),
    ("General Science", "Which lens is used to correct Myopia (short-sightedness)?", ["Concave Lens", "Convex Lens", "Cylindrical Lens", "Bifocal Lens"], 0, "A diverging concave lens corrects myopia."),
    ("General Science", "Brass is an alloy of:", ["Copper and Zinc", "Copper and Tin", "Iron and Carbon", "Lead and Tin"], 0, "Brass is made of Copper and Zinc."),
    ("General Science", "Which gland is known as the 'Master Gland'?", ["Pituitary Gland", "Thyroid Gland", "Adrenal Gland", "Pancreas"], 0, "Pituitary gland regulates other endocrine glands."),
    ("General Science", "Which organ produces Insulin?", ["Pancreas", "Liver", "Kidney", "Spleen"], 0, "Beta cells in the pancreas produce insulin."),
    ("General Science", "What is the chemical formula of Baking Soda?", ["NaHCO3", "Na2CO3", "NaOH", "CaOCl2"], 0, "Sodium Bicarbonate (NaHCO3)."),
    ("General Science", "Bronze is an alloy of:", ["Copper and Tin", "Copper and Zinc", "Iron and Chromium", "Tin and Lead"], 0, "Bronze is an alloy of Copper and Tin."),
    ("General Science", "Which mirror is used as a rear-view mirror in vehicles?", ["Convex Mirror", "Concave Mirror", "Plane Mirror", "Parabolic Mirror"], 0, "Convex mirrors give a wider field of view."),
    ("General Science", "What is the unit of Electrical Resistance?", ["Ohm", "Ampere", "Volt", "Farad"], 0, "Electrical resistance is measured in Ohms."),
    ("General Science", "Which blood vessel carries oxygenated blood from lungs to heart?", ["Pulmonary Vein", "Pulmonary Artery", "Vena Cava", "Aorta"], 0, "Pulmonary veins carry oxygenated blood to the left atrium."),
]

GS_FALLBACK = HISTORY_FALLBACK + GEOGRAPHY_FALLBACK + GK_FALLBACK + SCIENCE_FALLBACK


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
        r = rng.choice([5, 10, 20])
        mult = rng.choice([4, 5, 8, 10, 12, 15, 20, 25])
        p = mult * (10000 // (r * r))
        diff = (p * r * r) // 10000
        opts, idx = _make_math_options(diff, rng, unit=" Rs")
        return ("Mathematics", f"Find the difference between Compound Interest and Simple Interest on Rs {p} at {r}% per annum for 2 years.", opts, idx, f"2-year CI - SI = P × (R/100)² = {p} × ({r}/100)² = Rs {diff}.")

    if template_idx == 1:
        speed_kmh = rng.choice([36, 54, 72, 90, 108])
        speed_ms = (speed_kmh * 5) // 18
        train_len = rng.choice([120, 150, 180, 200, 240, 300])
        bridge_len = speed_ms * rng.randint(12, 26) - train_len
        time_sec = (train_len + bridge_len) // speed_ms
        opts, idx = _make_math_options(time_sec, rng, unit=" sec")
        return ("Mathematics", f"A {train_len} m long train running at {speed_kmh} km/hr crosses a {bridge_len} m long bridge. How much time will it take?", opts, idx, f"Speed = {speed_ms} m/s. Total distance = {train_len+bridge_len} m. Time = {time_sec} sec.")

    if template_idx == 2:
        still = rng.choice([10, 12, 14, 15, 18, 20, 22])
        stream = rng.choice([2, 3, 4, 5])
        up_speed = still - stream
        hrs = rng.choice([2, 3, 4, 5])
        dist = up_speed * hrs
        opts, idx = _make_math_options(dist, rng, unit=" km")
        return ("Mathematics", f"A boat's speed in still water is {still} km/hr and the stream's speed is {stream} km/hr. How far will it travel upstream in {hrs} hours?", opts, idx, f"Upstream speed = {still} - {stream} = {up_speed} km/hr. Distance = {dist} km.")

    if template_idx == 3:
        pairs = [(10, 15, 30), (12, 20, 30), (15, 30, 30), (10, 20, 20), (12, 24, 24), (20, 30, 60)]
        a, b, ans = rng.choice(pairs)
        opts, idx = _make_math_options(ans, rng, unit=" hrs")
        return ("Mathematics", f"Pipe A can fill a tank in {a} hours and Pipe B can empty it in {b} hours. If both pipes are opened together, in how many hours will the tank be filled?", opts, idx, f"Net rate = 1/{a} - 1/{b} = 1/{ans} per hour -> {ans} hours.")

    if template_idx == 4:
        d1, d2 = rng.choice([(10, 20), (20, 25), (10, 30), (20, 30), (15, 20), (25, 20), (10, 15)])
        eq = d1 + d2 - (d1 * d2) / 100
        is_f = eq != int(eq)
        eq_val = round(eq, 2) if is_f else int(eq)
        opts, idx = _make_math_options(eq_val, rng, unit="%", is_float=is_f)
        return ("Mathematics", f"Two successive discounts of {d1}% and {d2}% are equivalent to a single discount of:", opts, idx, f"Equivalent discount = {d1} + {d2} - ({d1}×{d2})/100 = {eq_val}%.")

    if template_idx == 5:
        k = rng.randint(4, 18)
        ans = k * k - 2
        opts, idx = _make_math_options(ans, rng)
        return ("Mathematics", f"If x + (1/x) = {k}, find the value of x² + (1/x²).", opts, idx, f"x² + 1/x² = k² - 2 = {k}² - 2 = {ans}.")

    if template_idx == 6:
        cp = rng.choice([400, 500, 600, 800, 1000, 1200])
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
        return ("Mathematics", f"A shopkeeper marks an article at Rs {mp} (cost price Rs {cp}) and gives a discount of {disc}%. Find his profit percentage.", opts, idx, f"SP = Rs {sp}. Profit% = (({sp}-{cp})/{cp})×100 = {profit_pct}%.")

    if template_idx == 7:
        k = rng.choice([3, 4, 5, 6, 7])
        r1, r2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5)])
        a_now = r1 * k
        b_now = r2 * k
        yrs = rng.choice([4, 5, 6, 8])
        sum_future = a_now + b_now + 2 * yrs
        opts, idx = _make_math_options(a_now, rng, unit=" yrs")
        return ("Mathematics", f"The present ages of A and B are in the ratio {r1}:{r2}. After {yrs} years, the sum of their ages will be {sum_future} years. What is A's present age?", opts, idx, f"({r1}x + {yrs}) + ({r2}x + {yrs}) = {sum_future} => A's age = {a_now} yrs.")

    if template_idx == 8:
        hcf = rng.choice([6, 8, 9, 12, 15, 18, 21])
        m1, m2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (5, 7)])
        a = hcf * m1
        b = hcf * m2
        lcm = hcf * m1 * m2
        opts, idx = _make_math_options(b, rng)
        return ("Mathematics", f"The HCF and LCM of two numbers are {hcf} and {lcm} respectively. If one number is {a}, find the other number.", opts, idx, f"Other number = ({hcf} × {lcm}) / {a} = {b}.")

    if template_idx == 9:
        inc = rng.choice([20, 25, 50, 60])
        red = round((inc / (100 + inc)) * 100, 2)
        is_f = red != int(red)
        red_val = red if is_f else int(red)
        opts, idx = _make_math_options(red_val, rng, unit="%", is_float=is_f)
        return ("Mathematics", f"If the price of sugar increases by {inc}%, by what percentage must a family reduce its consumption so that expenditure remains unchanged?", opts, idx, f"Reduction % = [{inc} / (100 + {inc})] × 100 = {red_val}%.")

    s1, s2 = rng.choice([(20, 30), (30, 60), (40, 60), (20, 60), (15, 30), (24, 40)])
    avg_s = (2 * s1 * s2) // (s1 + s2)
    opts, idx = _make_math_options(avg_s, rng, unit=" km/hr")
    return ("Mathematics", f"A car travels from A to B at {s1} km/hr and returns from B to A at {s2} km/hr. Find the average speed for the whole journey.", opts, idx, f"Average Speed = (2 × {s1} × {s2}) / ({s1} + {s2}) = {avg_s} km/hr.")


def _generate_dynamic_reasoning(template_idx, rng):
    """Generates fresh Reasoning MCQs (Series, Coding, Ranking, Analogy)."""
    if template_idx == 0:
        # Arithmetic/Multiplier series: a_n = 2 * a_{n-1} + c
        start = rng.randint(2, 7)
        c = rng.randint(1, 5)
        seq = [start]
        for _ in range(4):
            seq.append(seq[-1] * 2 + c)
        ans = seq[-1] * 2 + c
        opts, idx = _make_math_options(ans, rng)
        return ("Reasoning", f"Find the missing number in the series: {', '.join(map(str, seq))}, ?", opts, idx, f"Pattern: (Previous × 2) + {c}. Next = {seq[-1]} × 2 + {c} = {ans}.")

    if template_idx == 1:
        # Difference of squares / n^2 + k
        base = rng.randint(2, 8)
        k = rng.randint(1, 4)
        seq = [(base + i) ** 2 + k for i in range(4)]
        ans = (base + 4) ** 2 + k
        opts, idx = _make_math_options(ans, rng)
        return ("Reasoning", f"Find the next term in the series: {', '.join(map(str, seq))}, ?", opts, idx, f"Pattern: n² + {k} starting from n={base}. Next = {base+4}² + {k} = {ans}.")

    if template_idx == 2:
        # Row ranking problem
        total = rng.randint(35, 65)
        left_r = rng.randint(10, 28)
        right_r = total - left_r + 1
        opts, idx = _make_math_options(right_r, rng)
        return ("Reasoning", f"In a row of {total} students, A is {left_r}th from the left end. What is A's position from the right end?", opts, idx, f"Position from right = {total} - {left_r} + 1 = {right_r}.")

    # Template 3: Letter shift coding
    words = ["TRAIN", "CLERK", "POLICE", "EXAM", "INDIA", "BENGAL", "BANK", "WATER"]
    word = rng.choice(words)
    shift = rng.choice([2, 3])
    coded = "".join(chr((ord(ch) - 65 + shift) % 26 + 65) for ch in word)
    wrong1 = "".join(chr((ord(ch) - 65 + shift + 1) % 26 + 65) for ch in word)
    wrong2 = "".join(chr((ord(ch) - 65 + shift - 1) % 26 + 65) for ch in word)
    wrong3 = coded[:-1] + chr((ord(coded[-1]) - 65 + 2) % 26 + 65)
    opts = [coded, wrong1, wrong2, wrong3]
    rng.shuffle(opts)
    return ("Reasoning", f"In a certain code language, every letter is shifted forward by +{shift} in the alphabet. How will '{word}' be written?", opts, opts.index(coded), f"Shifting each letter of {word} by +{shift} gives {coded}.")


def generate_math_set(rng, used_hashes, count):
    questions = []
    for i in range(count):
        t_idx = i % 11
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


def generate_reasoning_set(rng, used_hashes, last_day_hashes, count):
    pool = list(REASONING_PYQ)
    unseen = [item for item in pool if _q_hash(item[1]) not in used_hashes]
    if len(unseen) < min(count, 10):
        for item in pool:
            h = _q_hash(item[1])
            if h not in last_day_hashes:
                used_hashes.discard(h)
        unseen = [item for item in pool if _q_hash(item[1]) not in used_hashes]

    rng.shuffle(unseen)
    selected = []
    for subj, q_text, opts, ans_idx, exp in unseen[:count]:
        used_hashes.add(_q_hash(q_text))
        indexed = list(enumerate(opts))
        rng.shuffle(indexed)
        selected.append({
            "subject": subj,
            "question": q_text,
            "options": [o for _, o in indexed],
            "answer": [i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx][0],
            "explanation": exp
        })

    # Fill remainder with dynamic reasoning questions
    idx_dyn = 0
    while len(selected) < count:
        subj, q_text, opts, ans_idx, exp = _generate_dynamic_reasoning(idx_dyn % 4, rng)
        idx_dyn += 1
        qh = _q_hash(q_text)
        if qh not in used_hashes:
            used_hashes.add(qh)
            selected.append({"subject": subj, "question": q_text, "options": opts, "answer": ans_idx, "explanation": exp})
    return selected[:count]


def _pick_from_pool(pool, fallback_pool, rng, used_hashes, last_day_hashes, count):
    unseen = [item for item in pool if _q_hash(item[1]) not in used_hashes]
    if len(unseen) < count:
        unseen_fb = [item for item in fallback_pool if _q_hash(item[1]) not in used_hashes and item[1] not in [x[1] for x in unseen]]
        rng.shuffle(unseen_fb)
        combined = unseen + unseen_fb
    else:
        combined = unseen

    if len(combined) < count:
        for item in pool + fallback_pool:
            h = _q_hash(item[1])
            if h not in last_day_hashes:
                used_hashes.discard(h)
        unseen = [item for item in pool if _q_hash(item[1]) not in used_hashes]
        unseen_fb = [item for item in fallback_pool if _q_hash(item[1]) not in used_hashes and item[1] not in [x[1] for x in unseen]]
        combined = unseen + unseen_fb

    rng.shuffle(combined)
    chosen = combined[:count]
    if len(chosen) < count:
        chosen_texts = {x[1] for x in chosen}
        extra = [x for x in (pool + fallback_pool) if x[1] not in chosen_texts]
        rng.shuffle(extra)
        chosen.extend(extra[: count - len(chosen)])

    selected = []
    for subj, q_text, opts, ans_idx, exp in chosen:
        used_hashes.add(_q_hash(q_text))
        indexed = list(enumerate(opts))
        rng.shuffle(indexed)
        selected.append({
            "subject": subj,
            "question": q_text,
            "options": [o for _, o in indexed],
            "answer": [i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx][0],
            "explanation": exp
        })
    return selected[:count]


def _build_exam_set(exam_key, cfg, exam_pyq_pool, rng, used_by_subj, last_day_hashes):
    questions = []
    sections = cfg["sections"]

    if sections.get("gs", 0) > 0:
        key = f"{exam_key}_gs"
        u = set(used_by_subj.get(key, []))
        questions.extend(_pick_from_pool(exam_pyq_pool, GS_FALLBACK, rng, u, last_day_hashes, sections["gs"]))
        used_by_subj[key] = list(u)[-250:]

    if sections.get("math", 0) > 0:
        key = f"{exam_key}_math"
        u = set(used_by_subj.get(key, []))
        questions.extend(generate_math_set(rng, u, sections["math"]))
        used_by_subj[key] = list(u)[-250:]

    if sections.get("reasoning", 0) > 0:
        key = f"{exam_key}_reasoning"
        u = set(used_by_subj.get(key, []))
        questions.extend(generate_reasoning_set(rng, u, last_day_hashes, sections["reasoning"]))
        used_by_subj[key] = list(u)[-250:]

    if sections.get("english", 0) > 0:
        key = f"{exam_key}_english"
        u = set(used_by_subj.get(key, []))
        questions.extend(_pick_from_pool(ENGLISH_PYQ, ENGLISH_PYQ, rng, u, last_day_hashes, sections["english"]))
        used_by_subj[key] = list(u)[-250:]

    for idx, q in enumerate(questions, start=1):
        q["id"] = idx
    return questions


def _archive_quiz(base_dir, quiz_data):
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


EXAM_CONFIGS = {
    "all": {
        "label": "All Exams Mixed (75 MCQs)",
        "pattern_note": "75 MCQs • 60 Mins • +1 / -0.25 Negative Marking",
        "time_limit_minutes": 60,
        "marks_per_q": 1.0,
        "negative_mark": 0.25,
        "sections": {"gs": 30, "math": 15, "reasoning": 15, "english": 15},
    },
    "psc": {
        "label": "WBPSC Clerkship / Prelims Pattern",
        "pattern_note": "75 MCQs • 65 Mins • +1 / -0.25 Negative Marking (GS 30 + Math 23 + Eng 22)",
        "time_limit_minutes": 65,
        "marks_per_q": 1.0,
        "negative_mark": 0.25,
        "sections": {"gs": 30, "math": 23, "english": 22},
    },
    "ssc": {
        "label": "SSC CGL / CHSL Tier-1 Pattern",
        "pattern_note": "75 MCQs • 45 Mins • +2 / -0.50 Negative Marking (Reas 19 + GA 19 + Math 19 + Eng 18)",
        "time_limit_minutes": 45,
        "marks_per_q": 2.0,
        "negative_mark": 0.50,
        "sections": {"gs": 19, "math": 19, "reasoning": 19, "english": 18},
    },
    "rail": {
        "label": "Railway RRB NTPC CBT-1 Pattern",
        "pattern_note": "75 MCQs • 65 Mins • +1 / -0.33 Negative Marking (GA 30 + Math 23 + Reas 22)",
        "time_limit_minutes": 65,
        "marks_per_q": 1.0,
        "negative_mark": 0.33,
        "sections": {"gs": 30, "math": 23, "reasoning": 22},
    },
    "police": {
        "label": "WB Police Constable Official Pattern",
        "pattern_note": "85 MCQs • 60 Mins • +1 / -0.25 Negative Marking (GK 25 + Math 25 + Reas 25 + Eng 10)",
        "time_limit_minutes": 60,
        "marks_per_q": 1.0,
        "negative_mark": 0.25,
        "sections": {"gs": 25, "math": 25, "reasoning": 25, "english": 10},
    },
}


def generate_daily_quiz(output_path=None, target_date=None, force=False):
    """
    Generates multi-exam (75-85 MCQs) sets matching official exam patterns,
    syllabi, countdown time limits, and negative marking.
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

    if not force and today_str in history.get("dates", {}) and os.path.exists(output_path):
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if (
                existing.get("date") == today_str
                and existing.get("schema_version") == 2
                and "exams" in existing
                and len(existing["exams"].get("all", {}).get("questions", [])) == 75
            ):
                print(f"[Quiz] Official-pattern 75/85-MCQ sets for {today_str} already exist.")
                _archive_quiz(base_dir, existing)
                return output_path
        except Exception:
            pass

    used_by_subj = history.setdefault("used_by_subject", {})
    sorted_dates = sorted(history.get("dates", {}).keys())
    last_day_hashes = set(history["dates"][sorted_dates[-1]]) if sorted_dates else set()

    all_mixed_pool = PSC_PYQ + SSC_PYQ + RAIL_PYQ + POLICE_PYQ
    pools = {
        "all": all_mixed_pool,
        "psc": PSC_PYQ,
        "ssc": SSC_PYQ,
        "rail": RAIL_PYQ,
        "police": POLICE_PYQ,
    }

    exams = {}
    for ex_key, cfg in EXAM_CONFIGS.items():
        qs = _build_exam_set(ex_key, cfg, pools[ex_key], rng, used_by_subj, last_day_hashes)
        exams[ex_key] = {
            "label": cfg["label"],
            "pattern_note": cfg["pattern_note"],
            "time_limit_minutes": cfg["time_limit_minutes"],
            "marks_per_q": cfg["marks_per_q"],
            "negative_mark": cfg["negative_mark"],
            "total_questions": len(qs),
            "max_marks": round(len(qs) * cfg["marks_per_q"], 2),
            "questions": qs,
        }

    today_hashes = []
    for ex_data in exams.values():
        for q in ex_data["questions"]:
            today_hashes.append(_q_hash(q["question"]))
    history.setdefault("dates", {})[today_str] = list(set(today_hashes))

    quiz_data = {
        "schema_version": 2,
        "date": today_str,
        "display_date": display_date,
        "title": f"Daily Official-Pattern Mock Test ({display_date})",
        "exam_level": "WBPSC • SSC CGL • RRB NTPC • WB Police (With Negative Marking & Timer)",
        "total_questions": 75,
        "subjects": ["Mathematics", "Reasoning", "English", "History", "Geography", "GK & Polity", "General Science"],
        "exams": exams,
        "questions": exams["all"]["questions"],
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

    _archive_quiz(base_dir, quiz_data)
    save_quiz_history(history_path, history)
    print(f"[Quiz] Generated official-pattern 75/85-MCQ sets for {today_str} -> {output_path}")
    return output_path


if __name__ == "__main__":
    generate_daily_quiz(force=True)
