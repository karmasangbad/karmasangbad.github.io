import os
import json
import random
from datetime import datetime

# Curated PSC / Rail / Police Exam-Level Question Bank (History, Geography, GK & Polity, General Science)
# Dynamic Math questions are generated algorithmically per day so every day is unique.

HISTORY_BANK = [
    ("Who founded the 'Brahmo Samaj' in 1828?", ["Raja Ram Mohan Roy", "Swami Vivekananda", "Ishwar Chandra Vidyasagar", "Dayananda Saraswati"], 0, "Raja Ram Mohan Roy founded the Brahmo Samaj in Calcutta in 1828."),
    ("In which year did the Battle of Plassey take place?", ["1757", "1764", "1773", "1857"], 0, "The Battle of Plassey was fought on 23 June 1757 between the British East India Company and Siraj-ud-Daulah."),
    ("Who was the first Governor-General of independent India?", ["Lord Mountbatten", "C. Rajagopalachari", "Dr. Rajendra Prasad", "Warren Hastings"], 0, "Lord Mountbatten served as the first Governor-General of independent India (1947-1948)."),
    ("The 'Quit India Movement' was launched in which year?", ["1942", "1930", "1920", "1945"], 0, "Mahatma Gandhi launched the Quit India Movement on 8 August 1942 in Bombay."),
    ("Who wrote the famous book 'Anandamath'?", ["Bankim Chandra Chattopadhyay", "Rabindranath Tagore", "Sarat Chandra Chattopadhyay", "Dinabandhu Mitra"], 0, "Bankim Chandra Chattopadhyay wrote Anandamath (1882), which contains 'Vande Mataram'."),
    ("Which Gupta ruler is known as the 'Napoleon of India'?", ["Samudragupta", "Chandragupta I", "Chandragupta II", "Skandagupta"], 0, "Historian V.A. Smith called Samudragupta the 'Napoleon of India' for his extensive military conquests."),
    ("Where did Gautama Buddha deliver his first sermon?", ["Sarnath", "Bodh Gaya", "Lumbini", "Kushinagar"], 0, "Buddha delivered his first sermon (Dharmachakrapravartana) at Sarnath near Varanasi."),
    ("Who founded the 'Forward Bloc' in 1939?", ["Subhas Chandra Bose", "Jawaharlal Nehru", "Bhagat Singh", "Chittaranjan Das"], 0, "Subhas Chandra Bose founded the All India Forward Bloc in 1939 after resigning from Congress."),
    ("The Permanent Settlement of Bengal (1793) was introduced by:", ["Lord Cornwallis", "Lord Dalhousie", "Lord Wellesley", "Robert Clive"], 0, "Lord Cornwallis introduced the Permanent Settlement (Zamindari system) in 1793."),
    ("Who was the first woman President of the Indian National Congress?", ["Annie Besant", "Sarojini Naidu", "Sucheta Kripalani", "Vijaya Lakshmi Pandit"], 0, "Annie Besant became the first woman President of INC at the 1917 Calcutta Session."),
    ("The Jallianwala Bagh massacre occurred on:", ["13 April 1919", "13 April 1920", "15 August 1919", "23 March 1931"], 0, "The Jallianwala Bagh massacre took place in Amritsar on 13 April 1919."),
    ("Who built the 'Adina Mosque' in Pandua, Bengal?", ["Sikandar Shah", "Iliyas Shah", "Alauddin Hussain Shah", "Ghiyasuddin Azam Shah"], 0, "Sultan Sikandar Shah of the Ilyas Shahi dynasty built the Adina Mosque in 1373."),
    ("Who gave the slogan 'Inquilab Zindabad' popularised during the freedom struggle?", ["Hasrat Mohani", "Bhagat Singh", "Chandrashekhar Azad", "Ram Prasad Bismil"], 0, "Coined by Maulana Hasrat Mohani in 1921 and popularised by Bhagat Singh."),
    ("The Indus Valley site 'Lothal' is located in which modern state?", ["Gujarat", "Rajasthan", "Haryana", "Punjab"], 0, "Lothal, famous for its ancient dockyard, is located in Gujarat."),
    ("Who was the last Viceroy of British India?", ["Lord Mountbatten", "Lord Wavell", "Lord Linlithgow", "Lord Irwin"], 0, "Lord Mountbatten was the last Viceroy of India."),
    ("The 'Dandi March' (Salt Satyagraha) started in:", ["March 1930", "April 1929", "August 1942", "January 1922"], 0, "Gandhiji started the Dandi March from Sabarmati Ashram on 12 March 1930."),
    ("Who founded the 'Atmiya Sabha' in 1815?", ["Raja Ram Mohan Roy", "Debendranath Tagore", "Keshab Chandra Sen", "Henry Derozio"], 0, "Raja Ram Mohan Roy founded Atmiya Sabha in Calcutta in 1815."),
    ("In which session of Congress was 'Purna Swaraj' (Complete Independence) declared?", ["Lahore Session 1929", "Calcutta Session 1928", "Karachi Session 1931", "Surat Session 1907"], 0, "The Lahore Session of 1929 under Jawaharlal Nehru passed the Purna Swaraj resolution."),
    ("Who was the court poet of Harshavardhana?", ["Banabhatta", "Kalidasa", "Harisena", "Ravikirti"], 0, "Banabhatta was the court poet of King Harshavardhana and wrote Harshacharita."),
    ("The 'Doctrine of Lapse' was introduced by:", ["Lord Dalhousie", "Lord Curzon", "Lord Canning", "Lord Ripon"], 0, "Lord Dalhousie used the Doctrine of Lapse to annex states like Satara, Jhansi, and Nagpur."),
]

GEOGRAPHY_BANK = [
    ("Which river is known as the 'Sorrow of Bengal'?", ["Damodar", "Kosi", "Hooghly", "Teesta"], 0, "The Damodar River was historically called the 'Sorrow of Bengal' due to frequent floods."),
    ("Which is the longest river in India?", ["Ganga", "Godavari", "Brahmaputra", "Yamuna"], 0, "The Ganga (2,525 km) is the longest river flowing through India."),
    ("Where is the 'Sundarbans National Park' located?", ["West Bengal", "Odisha", "Assam", "Bihar"], 0, "Sundarbans National Park is located in South 24 Parganas, West Bengal."),
    ("Which state has the longest coastline in India?", ["Gujarat", "Andhra Pradesh", "Tamil Nadu", "Maharashtra"], 0, "Gujarat has the longest coastline in India (~1,600 km)."),
    ("Which pass connects Sikkim with Tibet (China)?", ["Nathu La", "Zoji La", "Rohtang Pass", "Shipki La"], 0, "Nathu La is a mountain pass in the Himalayas connecting Sikkim with Tibet."),
    ("Kaziranga National Park in Assam is famous for:", ["One-horned Rhinoceros", "Asiatic Lion", "Bengal Tiger", "Snow Leopard"], 0, "Kaziranga is a UNESCO World Heritage site famous for the Indian one-horned rhinoceros."),
    ("Which planet is known as the 'Morning Star' and 'Evening Star'?", ["Venus", "Mars", "Mercury", "Jupiter"], 0, "Venus is the brightest planet and is commonly called the Morning Star and Evening Star."),
    ("The Tropic of Cancer passes through how many Indian states?", ["8", "6", "7", "9"], 0, "The Tropic of Cancer passes through 8 Indian states including West Bengal, Gujarat, and Rajasthan."),
    ("Which soil is most suitable for cotton cultivation in India?", ["Black Soil (Regur)", "Alluvial Soil", "Red Soil", "Laterite Soil"], 0, "Black cotton soil (Regur soil) retains moisture well and is ideal for cotton."),
    ("Hirakud Dam is built across which river?", ["Mahanadi", "Godavari", "Krishna", "Narmada"], 0, "Hirakud Dam in Odisha is built across the Mahanadi River."),
    ("Which is the highest peak in India (under Indian administration)?", ["Kanchenjunga", "Nanda Devi", "Kamet", "Anamudi"], 0, "Kanchenjunga (8,586 m) in Sikkim is the highest mountain peak in India."),
    ("Chilika Lake, India's largest brackish water lagoon, is in:", ["Odisha", "Andhra Pradesh", "West Bengal", "Kerala"], 0, "Chilika Lake is located in Odisha."),
    ("Which city is known as the 'Manchester of India'?", ["Ahmedabad", "Surat", "Coimbatore", "Kanpur"], 0, "Ahmedabad is called the 'Manchester of India' due to its cotton textile industry."),
    ("Which layer of the atmosphere contains the Ozone Layer?", ["Stratosphere", "Troposphere", "Mesosphere", "Thermosphere"], 0, "The ozone layer is concentrated in the lower portion of the Stratosphere."),
    ("Teesta River is a tributary of which major river?", ["Brahmaputra", "Ganga", "Indus", "Mahanadi"], 0, "Teesta originates in Sikkim and joins the Brahmaputra (Jamuna) in Bangladesh."),
    ("Which is the smallest state of India by area?", ["Goa", "Sikkim", "Tripura", "Mizoram"], 0, "Goa is the smallest state in India by area (3,702 sq km)."),
    ("Silent Valley National Park is located in:", ["Kerala", "Karnataka", "Tamil Nadu", "Uttarakhand"], 0, "Silent Valley National Park is in the Nilgiri Hills of Kerala."),
    ("Which ocean is the deepest ocean in the world?", ["Pacific Ocean", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean"], 0, "The Pacific Ocean contains the Mariana Trench, the deepest point on Earth."),
    ("Loktak Lake, famous for floating Phumdis, is in which state?", ["Manipur", "Mizoram", "Meghalaya", "Assam"], 0, "Loktak Lake is the largest freshwater lake in Northeast India, located in Manipur."),
    ("Rabi crops are generally harvested in which months?", ["March - April", "October - November", "June - July", "December - January"], 0, "Rabi crops (like wheat, mustard) are sown in winter and harvested in spring (March-April)."),
]

GK_POLITY_BANK = [
    ("Which Article of the Indian Constitution deals with 'Abolition of Untouchability'?", ["Article 17", "Article 14", "Article 19", "Article 21"], 0, "Article 17 abolishes untouchability and forbids its practice in any form."),
    ("Who is known as the 'Father of the Indian Constitution'?", ["Dr. B.R. Ambedkar", "Dr. Rajendra Prasad", "Jawaharlal Nehru", "B.N. Rau"], 0, "Dr. B.R. Ambedkar was the Chairman of the Drafting Committee of the Indian Constitution."),
    ("What is the minimum age required to become a member of the Lok Sabha?", ["25 years", "21 years", "30 years", "35 years"], 0, "A citizen must be at least 25 years old to contest Lok Sabha elections."),
    ("Who appoints the Chief Justice of India?", ["The President of India", "The Prime Minister", "The Lok Sabha Speaker", "The Law Minister"], 0, "Under Article 124, the President of India appoints the Chief Justice of India."),
    ("Which Constitutional Amendment lowered the voting age from 21 to 18 years?", ["61st Amendment", "42nd Amendment", "44th Amendment", "73rd Amendment"], 0, "The 61st Constitutional Amendment Act, 1988 lowered the voting age from 21 to 18."),
    ("Where is the headquarters of the Reserve Bank of India (RBI) located?", ["Mumbai", "New Delhi", "Kolkata", "Chennai"], 0, "RBI's central office was moved from Calcutta to Mumbai in 1937."),
    ("Who was the first Indian to win the Nobel Prize?", ["Rabindranath Tagore", "C.V. Raman", "Amartya Sen", "Mother Teresa"], 0, "Rabindranath Tagore won the Nobel Prize in Literature in 1913 for 'Gitanjali'."),
    ("How many schedules are currently in the Constitution of India?", ["12", "8", "10", "14"], 0, "Originally 8 schedules, the Indian Constitution currently has 12 schedules."),
    ("The Panchayati Raj system was constitutionalized by which Amendment?", ["73rd Amendment", "74th Amendment", "42nd Amendment", "86th Amendment"], 0, "The 73rd Amendment Act, 1992 gave constitutional status to Panchayati Raj Institutions."),
    ("Which is the national aquatic animal of India?", ["Ganges River Dolphin", "Olive Ridley Turtle", "Gharial", "Golden Mahseer"], 0, "The Ganges River Dolphin was declared the National Aquatic Animal of India in 2009."),
    ("Who administers the oath of office to the President of India?", ["Chief Justice of India", "Prime Minister", "Vice President", "Speaker of Lok Sabha"], 0, "Under Article 60, the Chief Justice of India administers the oath to the President."),
    ("ISRO (Indian Space Research Organisation) is headquartered in:", ["Bengaluru", "Hyderabad", "Sriharikota", "Thiruvananthapuram"], 0, "ISRO headquarters is located in Bengaluru, Karnataka."),
    ("National Voters' Day in India is celebrated every year on:", ["25 January", "26 January", "15 August", "2 October"], 0, "25 January marks the foundation day of the Election Commission of India (1950)."),
    ("Which body conducts the UPSC Civil Services Examination?", ["Union Public Service Commission", "Staff Selection Commission", "NITI Aayog", "Ministry of Home Affairs"], 0, "UPSC is a constitutional body under Article 315 that conducts Civil Services Exams."),
    ("Right to Education (Article 21A) makes education free and compulsory for ages:", ["6 to 14 years", "5 to 12 years", "6 to 18 years", "3 to 14 years"], 0, "Added by the 86th Amendment Act, 2002, Article 21A covers children aged 6 to 14 years."),
    ("Which city is home to the Eden Gardens cricket stadium?", ["Kolkata", "Mumbai", "Delhi", "Chennai"], 0, "Eden Gardens is located in Kolkata, West Bengal."),
    ("What is the currency of Japan?", ["Yen", "Won", "Yuan", "Baht"], 0, "The Japanese Yen (JPY) is the official currency of Japan."),
    ("Who wrote the Indian National Anthem 'Jana Gana Mana'?", ["Rabindranath Tagore", "Bankim Chandra Chattopadhyay", "Sarojini Naidu", "Kazi Nazrul Islam"], 0, "Jana Gana Mana was composed by Rabindranath Tagore in Bengali."),
    ("Which day is observed as 'World Environment Day'?", ["5 June", "22 April", "16 September", "11 July"], 0, "World Environment Day is celebrated annually on 5 June."),
    ("In India, 'Money Bill' can only be introduced in:", ["Lok Sabha", "Rajya Sabha", "Either House", "Joint Sitting"], 0, "Under Article 110 & 109, a Money Bill can only be introduced in the Lok Sabha."),
]

SCIENCE_BANK = [
    ("What is the SI unit of Electric Current?", ["Ampere", "Volt", "Ohm", "Watt"], 0, "Ampere (A) is the SI base unit of electric current."),
    ("Which vitamin is essential for blood clotting?", ["Vitamin K", "Vitamin C", "Vitamin D", "Vitamin A"], 0, "Vitamin K helps produce prothrombin, a protein essential for blood clotting."),
    ("What is the chemical symbol of Gold?", ["Au", "Ag", "Fe", "Gd"], 0, "Au comes from the Latin word 'Aurum', meaning gold."),
    ("Which gas is most abundant in Earth's atmosphere?", ["Nitrogen", "Oxygen", "Carbon Dioxide", "Argon"], 0, "Nitrogen makes up about 78% of Earth's atmosphere."),
    ("What is the pH value of pure neutral water at 25°C?", ["7", "0", "14", "5.5"], 0, "Pure water has a neutral pH of 7."),
    ("Which organelle is called the 'Powerhouse of the Cell'?", ["Mitochondria", "Nucleus", "Ribosome", "Golgi Body"], 0, "Mitochondria generate ATP, the primary energy currency of the cell."),
    ("Deficiency of Vitamin C causes which disease?", ["Scurvy", "Rickets", "Beriberi", "Night Blindness"], 0, "Vitamin C (ascorbic acid) deficiency leads to Scurvy."),
    ("Sound waves cannot travel through:", ["Vacuum", "Steel", "Water", "Air"], 0, "Sound is a mechanical wave and requires a material medium; it cannot travel through vacuum."),
    ("Which metal is liquid at room temperature?", ["Mercury", "Sodium", "Lead", "Zinc"], 0, "Mercury (Hg) is the only metal that is liquid at standard room temperature."),
    ("What is the normal human body temperature in Celsius?", ["37°C", "35°C", "39°C", "98.6°C"], 0, "Normal human body temperature is approximately 37°C (98.6°F)."),
    ("Which blood group is known as the 'Universal Donor'?", ["O Negative", "AB Positive", "A Positive", "B Negative"], 0, "O Negative red blood cells lack A, B, and Rh antigens, making them universal donors."),
    ("What is the chemical formula of common table salt?", ["NaCl", "KCl", "NaHCO3", "CaCO3"], 0, "Table salt is Sodium Chloride (NaCl)."),
    ("Which lens is used to correct Myopia (short-sightedness)?", ["Concave Lens", "Convex Lens", "Cylindrical Lens", "Bifocal Lens"], 0, "A diverging (concave) lens corrects myopia by focusing light further back onto the retina."),
    ("Photosynthesis takes place primarily in which part of a plant cell?", ["Chloroplast", "Vacuole", "Mitochondria", "Lysosome"], 0, "Chloroplasts contain chlorophyll which absorbs sunlight for photosynthesis."),
    ("Brass is an alloy of:", ["Copper and Zinc", "Copper and Tin", "Iron and Carbon", "Lead and Tin"], 0, "Brass is an alloy made primarily of Copper (Cu) and Zinc (Zn)."),
    ("What is the speed of light in vacuum (approx)?", ["3 × 10^8 m/s", "3 × 10^6 m/s", "3 × 10^5 m/s", "3 × 10^10 m/s"], 0, "The speed of light in vacuum is approximately 3 × 10^8 meters per second."),
    ("Which gland is known as the 'Master Gland' of the human body?", ["Pituitary Gland", "Thyroid Gland", "Adrenal Gland", "Pancreas"], 0, "The pituitary gland regulates several other endocrine glands."),
    ("Dry ice is the solid form of:", ["Carbon Dioxide", "Nitrogen", "Water", "Oxygen"], 0, "Dry ice is solid Carbon Dioxide (CO2), which sublimates directly to gas."),
    ("Who discovered Penicillin?", ["Alexander Fleming", "Louis Pasteur", "Edward Jenner", "Robert Koch"], 0, "Alexander Fleming discovered penicillin in 1928."),
    ("Which instrument is used to measure atmospheric pressure?", ["Barometer", "Hygrometer", "Anemometer", "Thermometer"], 0, "A barometer measures atmospheric pressure."),
]


def _make_math_options(correct_val, rng, unit="", is_float=False):
    """Generates 4 distinct multiple-choice options including the correct answer."""
    options = [correct_val]
    offsets = [-4, -2, -1, 1, 2, 3, 5, 6, 8, 10, 12, -5, -8]
    rng.shuffle(offsets)
    for off in offsets:
        cand = round(correct_val + off, 2) if is_float else correct_val + off
        if cand > 0 and cand not in options:
            options.append(cand)
        if len(options) == 4:
            break
    while len(options) < 4:
        cand = correct_val + len(options) * 3 + 1
        if cand not in options:
            options.append(cand)

    rng.shuffle(options)
    ans_idx = options.index(correct_val)
    formatted = [f"{o}{unit}" for o in options]
    return formatted, ans_idx


def generate_daily_math_questions(rng, count=10):
    """Generates `count` fresh PSC/Rail/Police-level arithmetic & aptitude MCQs seeded by date."""
    questions = []

    # 1. Percentage
    p = rng.choice([10, 15, 20, 25, 30, 40])
    num = rng.choice([200, 300, 400, 500, 600, 800, 1200])
    ans = (p * num) // 100
    opts, idx = _make_math_options(ans, rng)
    questions.append({
        "subject": "Mathematics",
        "question": f"What is {p}% of {num}?",
        "options": opts,
        "answer": idx,
        "explanation": f"({p} / 100) × {num} = {ans}."
    })

    # 2. Profit & Loss
    cp = rng.choice([400, 500, 600, 800, 1000, 1200])
    profit_pct = rng.choice([10, 15, 20, 25])
    sp = cp + (cp * profit_pct) // 100
    opts, idx = _make_math_options(sp, rng, unit=" Rs")
    questions.append({
        "subject": "Mathematics",
        "question": f"An article is bought for Rs {cp} and sold at a profit of {profit_pct}%. Find the selling price.",
        "options": opts,
        "answer": idx,
        "explanation": f"SP = {cp} × (100 + {profit_pct}) / 100 = Rs {sp}."
    })

    # 3. Simple Interest
    principal = rng.choice([1000, 2000, 2500, 4000, 5000])
    rate = rng.choice([5, 6, 8, 10, 12])
    time_yr = rng.choice([2, 3, 4])
    si = (principal * rate * time_yr) // 100
    opts, idx = _make_math_options(si, rng, unit=" Rs")
    questions.append({
        "subject": "Mathematics",
        "question": f"Find the Simple Interest on Rs {principal} at {rate}% per annum for {time_yr} years.",
        "options": opts,
        "answer": idx,
        "explanation": f"SI = (P × R × T) / 100 = ({principal} × {rate} × {time_yr}) / 100 = Rs {si}."
    })

    # 4. Speed, Distance & Time
    speed = rng.choice([36, 45, 54, 72, 90])
    hrs = rng.choice([2, 3, 4, 5])
    dist = speed * hrs
    opts, idx = _make_math_options(dist, rng, unit=" km")
    questions.append({
        "subject": "Mathematics",
        "question": f"A train travels at a speed of {speed} km/hr. How much distance will it cover in {hrs} hours?",
        "options": opts,
        "answer": idx,
        "explanation": f"Distance = Speed × Time = {speed} × {hrs} = {dist} km."
    })

    # 5. Speed Conversion (km/hr to m/s)
    kmh = rng.choice([36, 54, 72, 90, 108])
    ms = (kmh * 5) // 18
    opts, idx = _make_math_options(ms, rng, unit=" m/s")
    questions.append({
        "subject": "Mathematics",
        "question": f"Convert a speed of {kmh} km/hr into m/s.",
        "options": opts,
        "answer": idx,
        "explanation": f"{kmh} × (5/18) = {ms} m/s."
    })

    # 6. Time & Work
    pairs = [(10, 15, 6), (12, 24, 8), (20, 30, 12), (15, 30, 10), (6, 12, 4)]
    a_days, b_days, together = rng.choice(pairs)
    opts, idx = _make_math_options(together, rng, unit=" days")
    questions.append({
        "subject": "Mathematics",
        "question": f"A can complete a work in {a_days} days and B can complete it in {b_days} days. In how many days can they complete it together?",
        "options": opts,
        "answer": idx,
        "explanation": f"Together = ({a_days} × {b_days}) / ({a_days} + {b_days}) = {together} days."
    })

    # 7. Average
    start = rng.randint(10, 30)
    nums = [start, start + 2, start + 4, start + 6, start + 8]
    avg = start + 4
    opts, idx = _make_math_options(avg, rng)
    questions.append({
        "subject": "Mathematics",
        "question": f"Find the average of {', '.join(map(str, nums))}.",
        "options": opts,
        "answer": idx,
        "explanation": f"Sum = {sum(nums)}, Count = 5. Average = {sum(nums)} / 5 = {avg}."
    })

    # 8. Ratio & Proportion
    r1, r2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (2, 5)])
    mult = rng.choice([10, 15, 20, 25, 30])
    total = (r1 + r2) * mult
    share_a = r1 * mult
    opts, idx = _make_math_options(share_a, rng, unit=" Rs")
    questions.append({
        "subject": "Mathematics",
        "question": f"Rs {total} is divided between A and B in the ratio {r1}:{r2}. What is A's share?",
        "options": opts,
        "answer": idx,
        "explanation": f"A's share = ({r1} / {r1 + r2}) × {total} = Rs {share_a}."
    })

    # 9. Number Series
    base = rng.randint(2, 9)
    diff = rng.randint(3, 9)
    seq = [base + i * diff for i in range(4)]
    ans_seq = base + 4 * diff
    opts, idx = _make_math_options(ans_seq, rng)
    questions.append({
        "subject": "Mathematics",
        "question": f"Find the next number in the series: {', '.join(map(str, seq))}, ?",
        "options": opts,
        "answer": idx,
        "explanation": f"Each term increases by +{diff}. Next term = {seq[-1]} + {diff} = {ans_seq}."
    })

    # 10. Rectangle Area / Perimeter
    length = rng.randint(12, 25)
    breadth = rng.randint(5, 11)
    perim = 2 * (length + breadth)
    opts, idx = _make_math_options(perim, rng, unit=" cm")
    questions.append({
        "subject": "Mathematics",
        "question": f"Find the perimeter of a rectangle with length {length} cm and breadth {breadth} cm.",
        "options": opts,
        "answer": idx,
        "explanation": f"Perimeter = 2 × (L + B) = 2 × ({length} + {breadth}) = {perim} cm."
    })

    return questions[:count]


def _pick_from_bank(bank, subject, rng, count=10):
    items = list(bank)
    rng.shuffle(items)
    selected = []
    for q_text, opts, ans_idx, exp in items[:count]:
        # Shuffle options too so answer position varies daily
        indexed = list(enumerate(opts))
        rng.shuffle(indexed)
        new_opts = [o for _, o in indexed]
        new_ans = [i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx][0]
        selected.append({
            "subject": subject,
            "question": q_text,
            "options": new_opts,
            "answer": new_ans,
            "explanation": exp
        })
    return selected


def generate_daily_quiz(output_path=None):
    """
    Generates a 50-question daily quiz JSON (10 Math, 10 History, 10 Geography,
    10 GK & Polity, 10 General Science) seeded by today's date (YYYY-MM-DD).
    """
    today_str = datetime.now().strftime("%Y-%m-%d")
    display_date = datetime.now().strftime("%d %b %Y")
    rng = random.Random(today_str)

    questions = []
    questions.extend(generate_daily_math_questions(rng, 10))
    questions.extend(_pick_from_bank(HISTORY_BANK, "History", rng, 10))
    questions.extend(_pick_from_bank(GEOGRAPHY_BANK, "Geography", rng, 10))
    questions.extend(_pick_from_bank(GK_POLITY_BANK, "GK & Polity", rng, 10))
    questions.extend(_pick_from_bank(SCIENCE_BANK, "General Science", rng, 10))

    # Number each question 1..50
    for idx, q in enumerate(questions, start=1):
        q["id"] = idx

    quiz_data = {
        "date": today_str,
        "display_date": display_date,
        "title": f"Daily 50-MCQ Govt Exam Mock Test ({display_date})",
        "exam_level": "PSC / Railway / Police / SSC",
        "total_questions": len(questions),
        "subjects": ["Mathematics", "History", "Geography", "GK & Polity", "General Science"],
        "questions": questions
    }

    if not output_path:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_path = os.path.join(base_dir, "assets", "data", "daily_quiz.json")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

    print(f"[Quiz] Generated {len(questions)} daily MCQs for {today_str} -> {output_path}")
    return output_path


if __name__ == "__main__":
    generate_daily_quiz()
