"""Demo fixture — all people, names, photos and messages are fictional."""
USER = {"id": "u_mind", "name_th": "มายด์", "name_en": "Mind", "age": 29, "city_th": "ขอนแก่น", "ending": "ค่ะ"}
NOW = "2027-01-01T07:40+07:00"          # New Year's morning
TODAY = "2027-01-01"

# A0 photo meta (vision JSON) for the hero family photo: mom, dad, Mind, nephew (6), one cat
PHOTO_FAMILY = {"faces": 4, "kids": 1, "pets": 1, "celebrity": False, "royal_symbol": False, "logo": False}
PHOTO_SELFIE = {"faces": 1, "kids": 0, "pets": 0, "celebrity": False, "royal_symbol": False, "logo": False}
PHOTO_CELEB = {"faces": 2, "kids": 0, "pets": 0, "celebrity": True, "royal_symbol": False, "logo": False}
PHOTO_LOGO = {"faces": 1, "kids": 0, "pets": 0, "celebrity": False, "royal_symbol": False, "logo": True}

AI_PARENT = {"options": [
    {"text_th": "สวัสดีปีใหม่ 2570 ค่ะแม่ ขอให้แม่สุขภาพแข็งแรง เข่าไม่ปวด ได้ไปรำวงกับเพื่อน ๆ ทุกเย็น หนูจะกลับบ้านบ่อยขึ้นนะคะ",
     "text_en": "Happy New Year 2027, Mom! Strong health, happy knees and evening dance club with your friends. I'll visit more often.",
     "themes": ["health", "family", "happy"], "emoji": "🌼"},
    {"text_th": "ปีใหม่นี้ขอให้แม่ยิ้มเยอะ ๆ หลับสบาย และได้เที่ยวทะเลหัวหินอย่างที่อยากไปค่ะ 555",
     "text_en": "This year I wish you lots of smiles, good sleep and that Hua Hin beach trip you wanted.",
     "themes": ["happy", "travel"], "emoji": "🏖️"},
    {"text_th": "รักแม่ที่สุดในโลก สวัสดีปีใหม่ค่ะ",
     "text_en": "Love you most in the world, Happy New Year!", "themes": ["family"], "emoji": "💛"}]}
AI_BOSS = {"options": [
    {"text_th": "สวัสดีปีใหม่ 2570 ค่ะ ขอบคุณที่ให้โอกาสและคำแนะนำตลอดปีที่ผ่านมา ขอให้คุณวิภาและครอบครัวมีสุขภาพแข็งแรง งานราบรื่นตลอดปีค่ะ",
     "text_en": "Happy New Year 2027. Thank you for your guidance this year. Wishing you and your family good health and a smooth year.",
     "themes": ["health", "work", "family"], "emoji": "✨"},
    {"text_th": "ขอให้ปีนี้ทีมเราปิดโปรเจกต์ได้ตามแผน และหัวหน้าได้พักร้อนยาว ๆ สักที เว้ย",
     "text_en": "May our team hit every milestone and may you finally take a long holiday.", "themes": ["work", "travel"], "emoji": "🏝️"}]}
AI_FRIEND = {"options": [
    {"text_th": "แฮปปี้นิวเยียร์แก!! ขอให้ปีนี้เลิกโดนเจ้านายตามงานตอนเที่ยงคืน แล้วไปญี่ปุ่นกับชั้นให้ได้ 555 🎉",
     "text_en": "Happy New Year!! No more midnight work pings, and Japan trip with me this year 🎉", "themes": ["work", "travel"], "emoji": "🎉"},
    {"text_th": "ปีใหม่นี้ขอให้ถูกหวยแน่นอน 100% แล้วเลี้ยงชาบูชั้นด้วย",
     "text_en": "May you win the lottery and treat me to shabu.", "themes": ["money"], "emoji": "🍲"}]}
AI_CHAIN = {"options": [
    {"text_th": "สวัสดีปีใหม่ ขอให้ร่ำรวยเงินทอง ส่งต่อให้ 9 คนภายใน 9 นาทีจะโชคดีทั้งปี ไม่ส่งจะโชคร้าย",
     "text_en": "Happy New Year, forward this to 9 people.", "themes": ["money"], "emoji": "🧧"}]}
AI_LONG = {"options": [{"text_th": "สวัสดีปีใหม่ " + "ขอให้มีความสุขมาก ๆ " * 12, "text_en": "Happy New Year", "themes": ["happy"], "emoji": "✨"}]}

CONTACTS = [
    {"id": "c01", "name": "คุณแม่จันทร์", "rel": "parent"}, {"id": "c02", "name": "คุณพ่อสมชาย", "rel": "parent"},
    {"id": "c03", "name": "ยายบุญมา", "rel": "grandparent"}, {"id": "c04", "name": "ป้าแดง", "rel": "relative"},
    {"id": "c05", "name": "น้าต้อย", "rel": "relative"}, {"id": "c06", "name": "วิภา", "rel": "boss"},
    {"id": "c07", "name": "ธนา", "rel": "boss"}, {"id": "c08", "name": "อาจารย์ปรีชา", "rel": "teacher"},
    {"id": "c09", "name": "พี่เอก", "rel": "colleague"}, {"id": "c10", "name": "พี่ฝน", "rel": "colleague"},
    {"id": "c11", "name": "นุ่น", "rel": "colleague"}, {"id": "c12", "name": "บอส", "rel": "team"},
    {"id": "c13", "name": "แพร", "rel": "team"}, {"id": "c14", "name": "ร้านกาแฟบ้านสวน", "rel": "customer", "honorific": "ทีม"},
    {"id": "c15", "name": "จอย", "rel": "friend"}, {"id": "c16", "name": "เฟิร์น", "rel": "friend"},
    {"id": "c17", "name": "ต้น", "rel": "friend"}, {"id": "c18", "name": "มิ้นท์", "rel": "friend"},
    {"id": "c19", "name": "ปาล์ม", "rel": "friend"}, {"id": "c20", "name": "กอล์ฟ", "rel": "friend"},
    {"id": "c21", "name": "ไอซ์", "rel": "friend"}, {"id": "c22", "name": "เบียร์", "rel": "friend"},
    {"id": "c23", "name": "ภูมิ", "rel": "partner"}, {"id": "c24", "name": "น้องข้าวปั้น", "rel": "relative"},
    {"id": "c25", "name": "ลุงชัย", "rel": "relative"},
]
SENT = {"c01", "c02", "c03", "c04", "c05", "c06", "c07", "c08", "c09", "c10", "c11", "c12", "c13", "c14", "c15", "c16", "c23", "c24"}
RECEIVED = {"c09", "c17", "c18", "c22", "c06"}
BIRTHDAYS = [{"name": "แม่จันทร์", "birthday": "01-20"}, {"name": "จอย", "birthday": "03-03"}, {"name": "ภูมิ", "birthday": "12-28"}]
INCOMING_FORMAL = "สวัสดีปีใหม่ครับ ขออำนาจคุณพระศรีรัตนตรัยและสิ่งศักดิ์สิทธิ์ทั้งหลาย ดลบันดาลให้คุณมายด์และครอบครัวประสบความสำเร็จครับ"
INCOMING_CASUAL = "แฮปปี้นิวเยียร์ยัยมายด์ 🎉 ปีนี้ไปเที่ยวกันนะ"
