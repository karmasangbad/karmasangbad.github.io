import os
import json
import hashlib
import random
from datetime import datetime

# Curated PSC / Rail / Police Exam-Level Question Banks (50 unique questions per subject = 200+ static + dynamic Math)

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
    ("Who was the founder of the Maurya Empire?", ["Chandragupta Maurya", "Ashoka", "Bindusara", "Brihadratha"], 0, "Chandragupta Maurya founded the Maurya Empire in 322 BCE with Kautilya's guidance."),
    ("In which year was the Battle of Buxar fought?", ["1764", "1757", "1761", "1772"], 0, "The Battle of Buxar was fought in October 1764 between the British EIC and combined Indian forces."),
    ("Who started the 'Arya Samaj' in 1875?", ["Swami Dayananda Saraswati", "Swami Vivekananda", "Ramakrishna Paramahamsa", "Jyotiba Phule"], 0, "Swami Dayananda Saraswati founded Arya Samaj in Bombay in 1875."),
    ("Who was the first Indian Governor-General of independent India?", ["C. Rajagopalachari", "Dr. Rajendra Prasad", "Sardar Patel", "Lord Mountbatten"], 0, "Chakravarti Rajagopalachari served as the only Indian Governor-General (1948-1950)."),
    ("The 'Partition of Bengal' in 1905 was ordered by:", ["Lord Curzon", "Lord Minto", "Lord Hardinge", "Lord Chelmsford"], 0, "Lord Curzon ordered the Partition of Bengal in 1905, sparking the Swadeshi Movement."),
    ("Who founded the 'Ramakrishna Mission' in 1897?", ["Swami Vivekananda", "Sri Ramakrishna", "Sister Nivedita", "Sarada Devi"], 0, "Swami Vivekananda founded the Ramakrishna Mission at Belur Math in 1897."),
    ("Which Mughal Emperor built the 'Buland Darwaza' at Fatehpur Sikri?", ["Akbar", "Shah Jahan", "Jahangir", "Humayun"], 0, "Akbar built Buland Darwaza in 1575 to commemorate his victory over Gujarat."),
    ("Who authored the 'Arthashastra'?", ["Kautilya (Chanakya)", "Megasthenes", "Kalhana", "Patanjali"], 0, "Kautilya (Chanakya) authored the Arthashastra, a treatise on statecraft and economics."),
    ("The 'Simon Commission' arrived in India in which year?", ["1928", "1927", "1930", "1931"], 0, "The Simon Commission arrived in Bombay in February 1928 and was greeted with 'Simon Go Back'."),
    ("Who was the founder of the 'Satyashodhak Samaj'?", ["Jyotiba Phule", "B.R. Ambedkar", "Narayana Guru", "Periyar"], 0, "Jyotiba Phule founded Satyashodhak Samaj in Maharashtra in 1873."),
    ("Which Sultan of Delhi introduced the 'Market Control Policy'?", ["Alauddin Khalji", "Muhammad bin Tughlaq", "Balban", "Iltutmish"], 0, "Alauddin Khalji introduced strict price and market regulations."),
    ("Who was the first President of the Indian National Congress (1885)?", ["Womesh Chandra Bonnerjee", "Dadabhai Naoroji", "Surendranath Banerjee", "A.O. Hume"], 0, "W.C. Bonnerjee presided over the first INC session in Bombay in December 1885."),
    ("The 'Chauri Chaura' incident (1922) led to the suspension of which movement?", ["Non-Cooperation Movement", "Civil Disobedience Movement", "Quit India Movement", "Swadeshi Movement"], 0, "Gandhiji suspended the Non-Cooperation Movement after the Chauri Chaura incident in Feb 1922."),
    ("Who wrote 'Indica', an account of Mauryan India?", ["Megasthenes", "Fa-Hien", "Hiuen Tsang", "Al-Biruni"], 0, "Megasthenes, the Greek ambassador to Chandragupta Maurya's court, wrote Indica."),
    ("Who was the leader of the 'Santhal Rebellion' (1855-56)?", ["Sidhu and Kanhu Murmu", "Birsa Munda", "Titu Mir", "Digambar Biswas"], 0, "Sidhu and Kanhu Murmu led the Santhal Hul rebellion against British & Zamindari oppression."),
    ("Which Chinese pilgrim visited India during the reign of Chandragupta II?", ["Fa-Hien", "Hiuen Tsang", "I-Tsing", "Marco Polo"], 0, "Fa-Hien visited India during the Gupta period under Chandragupta II."),
    ("Who founded the 'Servants of India Society' in 1905?", ["Gopal Krishna Gokhale", "Bal Gangadhar Tilak", "Lala Lajpat Rai", "M.G. Ranade"], 0, "Gopal Krishna Gokhale founded the Servants of India Society in Pune in 1905."),
    ("The 'Ilbert Bill' controversy occurred during the viceroyalty of:", ["Lord Ripon", "Lord Lytton", "Lord Dufferin", "Lord Curzon"], 0, "The Ilbert Bill (1883) was introduced during Lord Ripon's tenure."),
    ("Who gave the title 'Mahatma' to Rabindranath Tagore's contemporary Mohandas Karamchand Gandhi?", ["Rabindranath Tagore", "Subhas Chandra Bose", "Gopal Krishna Gokhale", "Jawaharlal Nehru"], 0, "Rabindranath Tagore is widely credited with popularising the title 'Mahatma' for Gandhiji."),
    ("Which Chola king built the Brihadisvara Temple at Thanjavur?", ["Rajaraja I", "Rajendra I", "Kulottunga I", "Vijayalaya"], 0, "Rajaraja Chola I completed the Brihadisvara Temple in 1010 CE."),
    ("Who was the first Indian woman to become President of the INC (Kanpur 1925)?", ["Sarojini Naidu", "Annie Besant", "Nellie Sengupta", "Indira Gandhi"], 0, "Sarojini Naidu became the first Indian woman President of INC at the 1925 Kanpur session."),
    ("The 'Cabinet Mission' came to India in:", ["1946", "1942", "1945", "1947"], 0, "The Cabinet Mission arrived in India in March 1946 to discuss transfer of power."),
    ("Who was known as the 'Grand Old Man of India'?", ["Dadabhai Naoroji", "Pherozeshah Mehta", "Gopal Krishna Gokhale", "Bipin Chandra Pal"], 0, "Dadabhai Naoroji was called the Grand Old Man of India and authored 'Poverty and Un-British Rule in India'."),
    ("In which year was the 'Vernacular Press Act' passed?", ["1878", "1882", "1905", "1858"], 0, "Lord Lytton passed the Vernacular Press Act in 1878 to curb Indian-language newspapers."),
    ("Who founded the 'Ghadar Party' in San Francisco in 1913?", ["Lala Hardayal", "Rash Behari Bose", "Bhagat Singh", "Surya Sen"], 0, "Lala Hardayal and Sohan Singh Bhakna founded the Ghadar Party in 1913."),
    ("Who led the Chittagong Armoury Raid in 1930?", ["Surya Sen", "Bagha Jatin", "Khudiram Bose", "Pritilata Waddedar"], 0, "Masterda Surya Sen led the Chittagong Armoury Raid on 18 April 1930."),
    ("The 'Third Battle of Panipat' (1761) was fought between the Marathas and:", ["Ahmad Shah Abdali", "Babur", "Nadir Shah", "Akbar"], 0, "Ahmad Shah Abdali defeated the Marathas in the Third Battle of Panipat in 1761."),
    ("Who introduced the 'Subsidiary Alliance' system in India?", ["Lord Wellesley", "Lord Cornwallis", "Warren Hastings", "Lord Hastings"], 0, "Lord Wellesley (1798-1805) extensively used the Subsidiary Alliance system."),
    ("Who composed the 'Rajatarangini', a history of Kashmir?", ["Kalhana", "Bilhana", "Banabhatta", "Somadeva"], 0, "Kalhana wrote Rajatarangini in Sanskrit in the 12th century."),
    ("In which year did the 'Bengal Famine' of the 20th century occur during WWII?", ["1943", "1939", "1945", "1941"], 0, "The Great Bengal Famine occurred in 1943."),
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
    ("Which river is known as 'Dakshin Ganga' (Ganga of the South)?", ["Godavari", "Krishna", "Kaveri", "Mahanadi"], 0, "The Godavari is the largest peninsular river and is called Dakshin Ganga."),
    ("Which is the largest freshwater lake in India?", ["Wular Lake", "Dal Lake", "Chilika Lake", "Pulicat Lake"], 0, "Wular Lake in Jammu & Kashmir is India's largest freshwater lake."),
    ("In which state is the 'Gir National Park' (home to Asiatic Lions) located?", ["Gujarat", "Madhya Pradesh", "Rajasthan", "Maharashtra"], 0, "Gir Forest National Park in Gujarat is the only natural habitat of the Asiatic Lion."),
    ("Which mountain range separates India from Tibet/China along the northern border?", ["Himalayas", "Vindhyas", "Satpuras", "Aravallis"], 0, "The Himalayas form the northern natural barrier of the Indian subcontinent."),
    ("Which is the oldest mountain range in India?", ["Aravalli Range", "Western Ghats", "Eastern Ghats", "Himalayas"], 0, "The Aravalli Range is one of the oldest fold mountain systems in the world."),
    ("Which Indian state is the largest producer of tea?", ["Assam", "West Bengal", "Kerala", "Tamil Nadu"], 0, "Assam is the largest tea-producing state in India, followed by West Bengal."),
    ("Where is the 'Farakka Barrage' located?", ["West Bengal", "Bihar", "Jharkhand", "Uttar Pradesh"], 0, "Farakka Barrage is built across the Ganga in Murshidabad district, West Bengal."),
    ("Which strait separates India from Sri Lanka?", ["Palk Strait", "Malacca Strait", "Hormuz Strait", "Bering Strait"], 0, "The Palk Strait separates Tamil Nadu (India) from Jaffna (Sri Lanka)."),
    ("Which planet has the most prominent ring system in our Solar System?", ["Saturn", "Jupiter", "Uranus", "Neptune"], 0, "Saturn is famous for its bright, extensive ring system."),
    ("Bhakra Nangal Dam is built across which river?", ["Sutlej", "Beas", "Ravi", "Chenab"], 0, "Bhakra Nangal Dam is built across the Sutlej River in Himachal Pradesh/Punjab."),
    ("Which Indian state has the highest population according to the 2011 Census?", ["Uttar Pradesh", "Maharashtra", "Bihar", "West Bengal"], 0, "Uttar Pradesh is India's most populous state."),
    ("Which river originates from Amarkantak Plateau and flows westward into the Arabian Sea?", ["Narmada", "Godavari", "Mahanadi", "Kaveri"], 0, "The Narmada originates at Amarkantak and flows westward through a rift valley."),
    ("Which is the highest waterfall in India (Kunchikal Falls) located in?", ["Karnataka", "Meghalaya", "Odisha", "Kerala"], 0, "Kunchikal Falls on the Varahi River is in Shimoga district, Karnataka."),
    ("Which desert is located in northwestern India?", ["Thar Desert", "Kutch Desert", "Gobi Desert", "Ladakh Cold Desert"], 0, "The Thar Desert (Great Indian Desert) lies primarily in Rajasthan."),
    ("Darjeeling is famous for tea and lies in which mountain range?", ["Lesser Himalayas (Siwalik/Darjeeling Hills)", "Vindhya Range", "Nilgiri Hills", "Satpura Range"], 0, "Darjeeling sits in the Darjeeling Himalayan hill region of West Bengal."),
    ("Which river is known as the 'Sorrow of Bihar'?", ["Kosi", "Gandak", "Son", "Damodar"], 0, "The Kosi River frequently shifts course and causes floods in Bihar."),
    ("Which island group of India is of coral origin?", ["Lakshadweep", "Andaman & Nicobar", "Majuli", "Sagar Island"], 0, "Lakshadweep consists of coral atolls in the Arabian Sea."),
    ("Which is the largest river island in the world, located in Assam?", ["Majuli", "Umananda", "Sagar", "Diu"], 0, "Majuli on the Brahmaputra River in Assam is the world's largest river island."),
    ("Indian Standard Time (IST) is based on which longitude?", ["82°30' E", "75°30' E", "90°00' E", "80°00' E"], 0, "IST is calculated from 82.5° E longitude passing near Mirzapur (UP)."),
    ("Which state is known as the 'Spice Garden of India'?", ["Kerala", "Karnataka", "Assam", "Andhra Pradesh"], 0, "Kerala is famous as the Spice Garden of India."),
    ("Jim Corbett National Park, India's first national park, is in:", ["Uttarakhand", "Himachal Pradesh", "Madhya Pradesh", "Assam"], 0, "Established in 1936 as Hailey National Park, it is located in Uttarakhand."),
    ("Which wind system brings the majority of rainfall to India?", ["South-West Monsoon", "North-East Monsoon", "Western Disturbances", "Trade Winds"], 0, "The South-West Monsoon (June-September) brings ~75% of India's annual rainfall."),
    ("Which port in West Bengal is a riverine port on the Hooghly River?", ["Kolkata Port (Syama Prasad Mookerjee Port)", "Haldia Port", "Paradip Port", "Kandla Port"], 0, "Kolkata Port is India's only major riverine port."),
    ("Which planet is closest to the Sun?", ["Mercury", "Venus", "Earth", "Mars"], 0, "Mercury is the innermost planet in our Solar System."),
    ("Nagarjuna Sagar Dam is built across which river?", ["Krishna", "Godavari", "Tungabhadra", "Kaveri"], 0, "Nagarjuna Sagar Dam is built across the Krishna River."),
    ("Which Indian state shares its border with the maximum number of states?", ["Uttar Pradesh", "Madhya Pradesh", "Assam", "Rajasthan"], 0, "Uttar Pradesh borders 8 states and 1 Union Territory (Delhi)."),
    ("Jaldapara National Park in West Bengal is famous for:", ["Indian One-horned Rhinoceros", "Snow Leopard", "Asiatic Lion", "Wild Ass"], 0, "Jaldapara in Alipurduar, West Bengal is famous for its one-horned rhino population."),
    ("What is the study of earthquakes called?", ["Seismology", "Meteorology", "Geology", "Volcanology"], 0, "Seismology is the scientific study of earthquakes and seismic waves."),
    ("Which city is located on the banks of the Musi River?", ["Hyderabad", "Lucknow", "Ahmedabad", "Surat"], 0, "Hyderabad sits on the banks of the Musi River."),
    ("Kolar Gold Fields (KGF) is located in which state?", ["Karnataka", "Andhra Pradesh", "Jharkhand", "Odisha"], 0, "Kolar Gold Fields is in Kolar district, Karnataka."),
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
    ("Who is the ex-officio Chairman of the Rajya Sabha?", ["The Vice President of India", "The President of India", "The Prime Minister", "The Speaker"], 0, "Under Article 64, the Vice President of India is the ex-officio Chairman of the Rajya Sabha."),
    ("What is the minimum age to be eligible for election as President of India?", ["35 years", "30 years", "25 years", "40 years"], 0, "Article 58 specifies a minimum age of 35 years for the President of India."),
    ("Which Constitutional Amendment is known as the 'Mini Constitution'?", ["42nd Amendment", "44th Amendment", "73rd Amendment", "1st Amendment"], 0, "The 42nd Amendment Act (1976) made sweeping changes including adding Fundamental Duties."),
    ("Fundamental Duties (Part IVA, Article 51A) were inspired by the constitution of:", ["USSR (Russia)", "USA", "UK", "Ireland"], 0, "Fundamental Duties were added in 1976 based on the Swaran Singh Committee, inspired by USSR."),
    ("Directive Principles of State Policy (DPSP) in India are borrowed from:", ["Ireland", "USA", "Canada", "Australia"], 0, "DPSP (Part IV) were borrowed from the Irish Constitution."),
    ("Where is the headquarters of UNESCO located?", ["Paris", "Geneva", "New York", "Vienna"], 0, "UNESCO headquarters is in Paris, France."),
    ("Who was the first woman Chief Minister of an Indian state?", ["Sucheta Kripalani", "Sarojini Naidu", "Mamata Banerjee", "Mayawati"], 0, "Sucheta Kripalani became Chief Minister of Uttar Pradesh in 1963."),
    ("Which Article empowers the President to declare a National Emergency?", ["Article 352", "Article 356", "Article 360", "Article 370"], 0, "Article 352 deals with National Emergency; Article 356 deals with President's Rule."),
    ("How many members can the President nominate to the Rajya Sabha?", ["12", "2", "10", "15"], 0, "The President can nominate 12 members with special knowledge in art, literature, science, or social service."),
    ("Which is the highest civilian award in India?", ["Bharat Ratna", "Padma Vibhushan", "Padma Bhushan", "Param Vir Chakra"], 0, "Bharat Ratna, instituted in 1954, is India's highest civilian honour."),
    ("Who wrote the book 'Discovery of India'?", ["Jawaharlal Nehru", "Mahatma Gandhi", "Subhas Chandra Bose", "A.P.J. Abdul Kalam"], 0, "Jawaharlal Nehru wrote 'The Discovery of India' while imprisoned in Ahmednagar Fort (1944)."),
    ("When is 'National Science Day' celebrated in India?", ["28 February", "15 September", "11 May", "22 December"], 0, "28 February commemorates C.V. Raman's discovery of the Raman Effect in 1928."),
    ("Who was the first Deputy Prime Minister of India?", ["Sardar Vallabhbhai Patel", "Morarji Desai", "Lal Bahadur Shastri", "Jagjivan Ram"], 0, "Sardar Vallabhbhai Patel served as India's first Deputy Prime Minister and Home Minister."),
    ("Which body replaced the Planning Commission in India in 2015?", ["NITI Aayog", "Finance Commission", "SEBI", "NABARD"], 0, "NITI Aayog (National Institution for Transforming India) was formed on 1 January 2015."),
    ("Which schedule of the Indian Constitution lists the 22 recognized languages?", ["8th Schedule", "7th Schedule", "10th Schedule", "12th Schedule"], 0, "The Eighth Schedule lists 22 official languages of India."),
    ("Who was the first Indian to go to space?", ["Rakesh Sharma", "Kalpana Chawla", "Sunita Williams", "Ravish Malhotra"], 0, "Squadron Leader Rakesh Sharma flew aboard Soyuz T-11 in April 1984."),
    ("The term 'Secular' and 'Socialist' were added to the Preamble by:", ["42nd Amendment", "44th Amendment", "24th Amendment", "1st Amendment"], 0, "Added to the Preamble by the 42nd Constitutional Amendment Act, 1976."),
    ("What is the tenure of a Rajya Sabha member?", ["6 years", "5 years", "4 years", "2 years"], 0, "Rajya Sabha is a permanent house; each member serves a 6-year term."),
    ("Which organization regulates the stock market in India?", ["SEBI", "RBI", "IRDAI", "NABARD"], 0, "Securities and Exchange Board of India (SEBI) regulates capital markets."),
    ("In which year was the Right to Information (RTI) Act enacted?", ["2005", "2002", "2008", "2010"], 0, "The RTI Act was enacted in June 2005 and came into force in October 2005."),
    ("Who was the Chairman of the Constituent Assembly of India?", ["Dr. Rajendra Prasad", "Dr. B.R. Ambedkar", "Sachchidananda Sinha", "H.C. Mookerjee"], 0, "Dr. Rajendra Prasad was elected permanent Chairman on 11 December 1946."),
    ("Which Indian city is known as the 'City of Joy'?", ["Kolkata", "Jaipur", "Bengaluru", "Udaipur"], 0, "Kolkata is famously known as the City of Joy."),
    ("Who is the Supreme Commander of the Indian Armed Forces?", ["The President of India", "The Prime Minister", "The Defence Minister", "The Chief of Defence Staff"], 0, "Under Article 53(2), the President is the Supreme Commander of the Defence Forces."),
    ("Which writ is issued to protect personal liberty against illegal detention?", ["Habeas Corpus", "Mandamus", "Certiorari", "Quo Warranto"], 0, "Habeas Corpus ('to have the body') orders authorities to produce a detained person before court."),
    ("Where is the International Court of Justice (ICJ) located?", ["The Hague (Netherlands)", "Geneva", "New York", "London"], 0, "The ICJ is seated at the Peace Palace in The Hague, Netherlands."),
    ("Who was the first Indian woman to climb Mount Everest?", ["Bachendri Pal", "Santosh Yadav", "Arunima Sinha", "Premlata Agarwal"], 0, "Bachendri Pal reached the summit of Mount Everest on 23 May 1984."),
    ("Which Indian state was the first to be formed on a linguistic basis (1953)?", ["Andhra Pradesh", "Tamil Nadu", "Maharashtra", "Gujarat"], 0, "Andhra State was formed on 1 October 1953 on a linguistic basis."),
    ("What is the full form of NABARD?", ["National Bank for Agriculture and Rural Development", "National Board for Agricultural Research and Development", "National Bureau of Rural Development", "None of these"], 0, "NABARD was established in 1982 on the recommendations of the B. Sivaraman Committee."),
    ("How many Fundamental Rights are currently guaranteed by the Indian Constitution?", ["6", "7", "8", "5"], 0, "Originally 7, after removing Right to Property (44th Amendment), there are 6 Fundamental Rights."),
    ("Which day is celebrated as 'Constitution Day' (Samvidhan Divas) in India?", ["26 November", "26 January", "15 August", "14 April"], 0, "On 26 November 1949, the Constituent Assembly adopted the Constitution of India."),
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
    ("What is the SI unit of Force?", ["Newton", "Joule", "Watt", "Pascal"], 0, "Newton (N) is the SI unit of force (1 N = 1 kg·m/s²)."),
    ("Which vitamin is synthesized in human skin in the presence of sunlight?", ["Vitamin D", "Vitamin A", "Vitamin E", "Vitamin B12"], 0, "UV-B rays in sunlight help synthesize Vitamin D in the skin."),
    ("What is the hardest naturally occurring substance on Earth?", ["Diamond", "Quartz", "Corundum", "Topaz"], 0, "Diamond scores 10 on the Mohs hardness scale."),
    ("Which gas is used in electric bulbs to prevent filament oxidation?", ["Argon / Nitrogen", "Oxygen", "Hydrogen", "Chlorine"], 0, "Inert Argon (often mixed with Nitrogen) prevents the tungsten filament from burning."),
    ("Which organ in the human body produces Insulin?", ["Pancreas", "Liver", "Kidney", "Spleen"], 0, "Beta cells in the Islets of Langerhans of the pancreas produce insulin."),
    ("What is the SI unit of Power?", ["Watt", "Joule", "Volt", "Coulomb"], 0, "Watt (W) equals 1 Joule per second."),
    ("Deficiency of Iodine causes which condition?", ["Goitre", "Anaemia", "Rickets", "Beriberi"], 0, "Iodine deficiency enlarges the thyroid gland, causing Goitre."),
    ("Which acid is found in lemon and citrus fruits?", ["Citric Acid", "Acetic Acid", "Lactic Acid", "Tartaric Acid"], 0, "Citrus fruits are rich in Citric Acid."),
    ("Red blood cells (RBCs) are formed in the:", ["Bone Marrow", "Liver", "Heart", "Lungs"], 0, "In adults, red blood cells are produced in the red bone marrow."),
    ("What is the chemical formula of Baking Soda?", ["NaHCO3", "Na2CO3", "NaOH", "CaOCl2"], 0, "Baking soda is Sodium Bicarbonate (NaHCO3)."),
    ("Which blood group is known as the 'Universal Recipient'?", ["AB Positive", "O Negative", "O Positive", "A Negative"], 0, "AB Positive individuals have neither anti-A, anti-B, nor anti-Rh antibodies."),
    ("Which instrument measures the purity of milk?", ["Lactometer", "Hydrometer", "Barometer", "Voltmeter"], 0, "A lactometer measures the specific gravity/purity of milk."),
    ("Which phenomenon causes the sky to appear blue?", ["Scattering of Light", "Refraction", "Dispersion", "Total Internal Reflection"], 0, "Rayleigh scattering scatters shorter blue wavelengths more strongly in the atmosphere."),
    ("What is the chemical name of Vitamin B1?", ["Thiamine", "Riboflavin", "Niacin", "Ascorbic Acid"], 0, "Vitamin B1 is Thiamine; its deficiency causes Beriberi."),
    ("Which metal is the best conductor of electricity?", ["Silver", "Copper", "Aluminium", "Gold"], 0, "Silver has the highest electrical conductivity of all metals."),
    ("Bronze is an alloy of:", ["Copper and Tin", "Copper and Zinc", "Iron and Chromium", "Tin and Lead"], 0, "Bronze is primarily an alloy of Copper and Tin."),
    ("Which part of the human eye controls the amount of light entering it?", ["Iris", "Retina", "Cornea", "Optic Nerve"], 0, "The iris adjusts the size of the pupil to regulate light entry."),
    ("How many chromosomes are present in a normal human body cell?", ["46 (23 pairs)", "44 (22 pairs)", "48 (24 pairs)", "23"], 0, "Human somatic cells have 46 chromosomes arranged in 23 pairs."),
    ("What is the SI unit of Frequency?", ["Hertz", "Decibel", "Newton", "Ohm"], 0, "Frequency is measured in Hertz (Hz), equal to cycles per second."),
    ("Which gas is primarily responsible for Global Warming (Greenhouse Effect)?", ["Carbon Dioxide", "Nitrogen", "Argon", "Helium"], 0, "Carbon Dioxide (CO2) is the primary anthropogenic greenhouse gas."),
    ("Who is known as the 'Father of Vaccination'?", ["Edward Jenner", "Louis Pasteur", "Robert Koch", "Jonas Salk"], 0, "Edward Jenner developed the smallpox vaccine in 1796."),
    ("What is the largest gland in the human body?", ["Liver", "Pancreas", "Thyroid", "Pituitary"], 0, "The liver is the largest internal organ and gland in the human body."),
    ("Which acid is present in vinegar?", ["Acetic Acid", "Formic Acid", "Citric Acid", "Oxalic Acid"], 0, "Vinegar is a dilute solution of Acetic Acid (CH3COOH)."),
    ("Which mirror is used as a rear-view mirror in vehicles?", ["Convex Mirror", "Concave Mirror", "Plane Mirror", "Parabolic Mirror"], 0, "Convex mirrors provide a wider field of view and upright images."),
    ("What is the unit of Electrical Resistance?", ["Ohm", "Ampere", "Volt", "Farad"], 0, "Electrical resistance is measured in Ohms (Ω)."),
    ("Which disease is caused by the bite of a female Anopheles mosquito?", ["Malaria", "Dengue", "Chikungunya", "Zika"], 0, "Female Anopheles mosquitoes transmit Plasmodium parasites causing Malaria."),
    ("What is the boiling point of water at standard atmospheric pressure?", ["100°C", "90°C", "110°C", "80°C"], 0, "Water boils at 100°C (212°F) at 1 atm pressure."),
    ("Which non-metal is a good conductor of electricity?", ["Graphite", "Sulphur", "Phosphorus", "Diamond"], 0, "Graphite (an allotrope of carbon) conducts electricity due to free delocalized electrons."),
    ("Which blood vessel carries oxygenated blood from the lungs to the heart?", ["Pulmonary Vein", "Pulmonary Artery", "Vena Cava", "Aorta"], 0, "Pulmonary veins carry oxygen-rich blood from the lungs to the left atrium."),
    ("Newton's First Law of Motion is also known as:", ["Law of Inertia", "Law of Momentum", "Law of Action-Reaction", "Law of Gravitation"], 0, "Newton's First Law states that an object remains at rest or uniform motion unless acted on by a net force."),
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
    offsets = [-6, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 8, 10, 12, -5, -8]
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


def _generate_one_math(template_idx, rng):
    if template_idx == 0:
        p = rng.choice([5, 10, 12, 15, 20, 25, 30, 35, 40, 45])
        num = rng.choice([120, 160, 200, 240, 300, 400, 500, 600, 800, 900, 1200, 1500])
        ans = (p * num) // 100
        opts, idx = _make_math_options(ans, rng)
        return ("Mathematics", f"What is {p}% of {num}?", opts, idx, f"({p} / 100) × {num} = {ans}.")
    if template_idx == 1:
        cp = rng.choice([250, 300, 400, 500, 600, 750, 800, 1000, 1200, 1500])
        profit_pct = rng.choice([10, 12, 15, 20, 25, 30])
        sp = cp + (cp * profit_pct) // 100
        opts, idx = _make_math_options(sp, rng, unit=" Rs")
        return ("Mathematics", f"An article is bought for Rs {cp} and sold at a profit of {profit_pct}%. Find the selling price.", opts, idx, f"SP = {cp} × (100 + {profit_pct}) / 100 = Rs {sp}.")
    if template_idx == 2:
        principal = rng.choice([1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000])
        rate = rng.choice([4, 5, 6, 8, 9, 10, 12])
        time_yr = rng.choice([2, 3, 4, 5])
        si = (principal * rate * time_yr) // 100
        opts, idx = _make_math_options(si, rng, unit=" Rs")
        return ("Mathematics", f"Find the Simple Interest on Rs {principal} at {rate}% per annum for {time_yr} years.", opts, idx, f"SI = ({principal} × {rate} × {time_yr}) / 100 = Rs {si}.")
    if template_idx == 3:
        speed = rng.choice([32, 36, 40, 45, 48, 54, 60, 65, 72, 80, 90])
        hrs = rng.choice([2, 3, 4, 5, 6])
        dist = speed * hrs
        opts, idx = _make_math_options(dist, rng, unit=" km")
        return ("Mathematics", f"A train travels at a speed of {speed} km/hr. How much distance will it cover in {hrs} hours?", opts, idx, f"Distance = Speed × Time = {speed} × {hrs} = {dist} km.")
    if template_idx == 4:
        kmh = rng.choice([18, 36, 54, 72, 90, 108, 126, 144])
        ms = (kmh * 5) // 18
        opts, idx = _make_math_options(ms, rng, unit=" m/s")
        return ("Mathematics", f"Convert a speed of {kmh} km/hr into m/s.", opts, idx, f"{kmh} × (5/18) = {ms} m/s.")
    if template_idx == 5:
        pairs = [(6, 12, 4), (10, 15, 6), (12, 24, 8), (15, 30, 10), (20, 30, 12), (24, 40, 15), (30, 60, 20)]
        a_days, b_days, together = rng.choice(pairs)
        opts, idx = _make_math_options(together, rng, unit=" days")
        return ("Mathematics", f"A can complete a work in {a_days} days and B can complete it in {b_days} days. In how many days can they complete it together?", opts, idx, f"Together = ({a_days} × {b_days}) / ({a_days} + {b_days}) = {together} days.")
    if template_idx == 6:
        start = rng.randint(8, 55)
        step = rng.choice([1, 2, 3, 4])
        nums = [start + i * step for i in range(5)]
        avg = nums[2]
        opts, idx = _make_math_options(avg, rng)
        return ("Mathematics", f"Find the average of {', '.join(map(str, nums))}.", opts, idx, f"Sum = {sum(nums)}, Count = 5. Average = {sum(nums)} / 5 = {avg}.")
    if template_idx == 7:
        r1, r2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (2, 5), (5, 7), (3, 7)])
        mult = rng.choice([10, 15, 20, 25, 30, 40, 50])
        total = (r1 + r2) * mult
        share_a = r1 * mult
        opts, idx = _make_math_options(share_a, rng, unit=" Rs")
        return ("Mathematics", f"Rs {total} is divided between A and B in the ratio {r1}:{r2}. What is A's share?", opts, idx, f"A's share = ({r1} / {r1 + r2}) × {total} = Rs {share_a}.")
    if template_idx == 8:
        base = rng.randint(2, 18)
        diff = rng.randint(3, 12)
        seq = [base + i * diff for i in range(4)]
        ans_seq = base + 4 * diff
        opts, idx = _make_math_options(ans_seq, rng)
        return ("Mathematics", f"Find the next number in the series: {', '.join(map(str, seq))}, ?", opts, idx, f"Each term increases by +{diff}. Next term = {seq[-1]} + {diff} = {ans_seq}.")
    if template_idx == 9:
        length = rng.randint(12, 35)
        breadth = rng.randint(5, 11)
        perim = 2 * (length + breadth)
        opts, idx = _make_math_options(perim, rng, unit=" cm")
        return ("Mathematics", f"Find the perimeter of a rectangle with length {length} cm and breadth {breadth} cm.", opts, idx, f"Perimeter = 2 × ({length} + {breadth}) = {perim} cm.")
    if template_idx == 10:
        mp = rng.choice([500, 800, 1000, 1200, 1500, 2000])
        disc = rng.choice([10, 15, 20, 25])
        sp = mp - (mp * disc) // 100
        opts, idx = _make_math_options(sp, rng, unit=" Rs")
        return ("Mathematics", f"The marked price of an item is Rs {mp}. If a discount of {disc}% is given, what is the selling price?", opts, idx, f"SP = {mp} - ({disc}% of {mp}) = Rs {sp}.")
    # Template 11: Area of rectangle
    length = rng.randint(10, 25)
    breadth = rng.randint(4, 12)
    area = length * breadth
    opts, idx = _make_math_options(area, rng, unit=" sq cm")
    return ("Mathematics", f"Find the area of a rectangle whose length is {length} cm and breadth is {breadth} cm.", opts, idx, f"Area = Length × Breadth = {length} × {breadth} = {area} sq cm.")


def generate_daily_math_questions(rng, used_hashes, count=10):
    """Generates `count` unique math MCQs not seen in `used_hashes`."""
    questions = []
    template_pool = list(range(12))
    rng.shuffle(template_pool)
    selected_templates = template_pool[:count]

    for t_idx in selected_templates:
        for _ in range(40):
            subj, q_text, opts, ans_idx, exp = _generate_one_math(t_idx, rng)
            qh = _q_hash(q_text)
            if qh not in used_hashes:
                used_hashes.add(qh)
                questions.append({
                    "subject": subj,
                    "question": q_text,
                    "options": opts,
                    "answer": ans_idx,
                    "explanation": exp
                })
                break
        else:
            questions.append({
                "subject": subj,
                "question": q_text,
                "options": opts,
                "answer": ans_idx,
                "explanation": exp
            })
    return questions[:count]


def _pick_from_bank(bank, subject, rng, used_hashes, last_day_hashes, count=10):
    """Picks `count` unseen questions for `subject`. Only resets subject pool when exhausted."""
    unseen = [item for item in bank if _q_hash(item[0]) not in used_hashes]
    if len(unseen) < count:
        # Reset this subject's used hashes while still excluding yesterday's questions
        for item in bank:
            h = _q_hash(item[0])
            if h not in last_day_hashes:
                used_hashes.discard(h)
        unseen = [item for item in bank if _q_hash(item[0]) not in used_hashes]

    rng.shuffle(unseen)
    chosen = unseen[:count]
    selected = []
    for q_text, opts, ans_idx, exp in chosen:
        used_hashes.add(_q_hash(q_text))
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


def generate_daily_quiz(output_path=None, target_date=None):
    """
    Generates a non-repetitive 50-question daily quiz JSON (10 Math, 10 History,
    10 Geography, 10 GK & Polity, 10 General Science) tracked via quiz_history.json.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    history_path = os.path.join(base_dir, "scripts", "quiz_history.json")
    history = load_quiz_history(history_path)

    dt = datetime.strptime(target_date, "%Y-%m-%d") if target_date else datetime.now()
    today_str = dt.strftime("%Y-%m-%d")
    display_date = dt.strftime("%d %b %Y")
    rng = random.Random(today_str)

    # If quiz for today already generated and recorded, return existing file unless forced
    if not output_path:
        output_path = os.path.join(base_dir, "assets", "data", "daily_quiz.json")

    if today_str in history.get("dates", {}) and os.path.exists(output_path):
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("date") == today_str and len(existing.get("questions", [])) == 50:
                print(f"[Quiz] Today's non-repetitive 50 MCQs for {today_str} already exist.")
                return output_path
        except Exception:
            pass

    used_by_subj = history.setdefault("used_by_subject", {})
    sorted_dates = sorted(history.get("dates", {}).keys())
    last_day_hashes = set(history["dates"][sorted_dates[-1]]) if sorted_dates else set()

    questions = []
    math_used = set(used_by_subj.get("Mathematics", []))
    questions.extend(generate_daily_math_questions(rng, math_used, 10))
    used_by_subj["Mathematics"] = list(math_used)[-200:]

    for subj, bank in [
        ("History", HISTORY_BANK),
        ("Geography", GEOGRAPHY_BANK),
        ("GK & Polity", GK_POLITY_BANK),
        ("General Science", SCIENCE_BANK),
    ]:
        s_used = set(used_by_subj.get(subj, []))
        questions.extend(_pick_from_bank(bank, subj, rng, s_used, last_day_hashes, 10))
        used_by_subj[subj] = list(s_used)

    today_hashes = [_q_hash(q["question"]) for q in questions]
    history.setdefault("dates", {})[today_str] = today_hashes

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

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

    save_quiz_history(history_path, history)
    print(f"[Quiz] Generated {len(questions)} unique non-repetitive MCQs for {today_str} -> {output_path}")
    return output_path


if __name__ == "__main__":
    generate_daily_quiz()
