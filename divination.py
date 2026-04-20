import json
import random
import os
import pymysql
from openai import OpenAI

# ---------- ENV VARIABLES ----------
endpoint = os.environ["endpoint"]
dbname = os.environ["dbname"]
username = os.environ["username"]
pwd = os.environ["pwd"]

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

S3_BUCKET = "yingli2026"

client = OpenAI(api_key=OPENAI_API_KEY)

# ---------- TAROT DECK ----------
tarot_deck = [
# major Arcana    
"fool","magician","high_priestess","empress","emperor","hierophant",
"lovers","chariot","strength","hermit","wheel_of_fortune","justice",
"hanged_man","death","temperance","devil","tower","star","moon",
"sun","judgement","world",

# wands
"wands1","wands2","wands3","wands4","wands5","wands6","wands7",
"wands8","wands9","wands10","page_of_wands","knight_of_wands",
"queen_of_wands","king_of_wands",

# cups
"cups1","cups2","cups3","cups4","cups5","cups6","cups7","cups8",
"cups9","cups10","page_of_cups","knight_of_cups","queen_of_cups",
"king_of_cups",

# swords
"swords1","swords2","swords3","swords4","swords5","swords6",
"swords7","swords8","swords9","swords10","page_of_swords",
"knight_of_swords","queen_of_swords","king_of_swords",

# pentacles
"pents1","pents2","pents3","pents4","pents5","pents6","pents7",
"pents8","pents9","pents10","page_of_pents","knight_of_pents",
"queen_of_pents","king_of_pents"
]


# ---------- DATABASE CONNECTION ----------
def get_dbConn():
    """
    Creates a pymysql connection object using Lambda
    environment variables and returns it
    """

    try:

        dbConn = pymysql.connect(
            host=endpoint,
            user=username,
            passwd=pwd,
            database=dbname,
            cursorclass=pymysql.cursors.DictCursor
        )

        return dbConn

    except Exception as err:
        print("**ERROR in get_dbConn():")
        print(str(err))
        return None




# ---------- DRAW CARDS ----------
def draw_cards(num_cards):

    try:
        selected = random.sample(tarot_deck, num_cards)

        cards = []

        for c in selected:
            orientation = random.choice(["upright", "reversed"])

            cards.append({
                "name": c,
                "orientation": orientation
            })

        return cards

    except Exception as err:
        print("**ERROR in draw_cards():")
        print(str(err))
        return []


# ---------- GENERATE TAGS ----------
def generate_tags(question):

    try:

        prompt = f"""
Extract 3 semantic tags describing the topic of this question.

Question: {question}

Return ONLY JSON list.
Example:
["career","decision","change"]
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

    
        content = response.choices[0].message.content.strip()

        start = content.find("[")
        end = content.rfind("]") + 1

        tags = json.loads(content[start:end])


        return tags

    except Exception as err:

        print("**ERROR in generate_tags():")
        print(str(err))

        return []


# ---------- GENERATE INTERPRETATION ----------
def generate_interpretation(question, cards):

    try:

        card_summary = ", ".join(
            [f"{c['name']} ({c['orientation']})" for c in cards]
        )

        prompt = f"""
User question: {question}

Tarot cards drawn:
{card_summary}

Provide a tarot interpretation.
"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )

        return response.choices[0].message.content

    except Exception as err:

        print("**ERROR in generate_interpretation():")
        print(str(err))

        return "Unable to generate interpretation at the moment."


# ---------- LAMBDA HANDLER ----------
def lambda_handler(event, context):

    conn = None
    cur = None

    try:

        body = json.loads(event["body"])

        user_id = body["user_id"]
        question = body["question"]

        draw_mode = body.get("draw_mode", "auto")
        mode = body.get("interpretation_mode", "guide")
        # default to 3 cards 
        num_cards = int(body.get("num_cards", 3))

        # -------- DRAW CARDS --------
        if draw_mode == "auto":
            cards = draw_cards(num_cards)
        else:
            cards = body.get("cards", [])

        if not cards:
            raise Exception("Card drawing failed")

        # -------- LLM --------
        tags = generate_tags(question)

        interpretation = generate_interpretation(question, cards)

        # -------- DB CONNECTION --------
        conn = get_dbConn()

        if conn is None:
            raise Exception("Database connection failed")

        cur = conn.cursor()

        # ensure user exists
        cur.execute(
            "INSERT IGNORE INTO user_tarot(user_id) VALUES(%s)",
            (user_id,)
        )

        # insert reading
        cur.execute(
            """
            INSERT INTO readings(user_id, question, interpretation, interpretation_mode)
            VALUES(%s,%s,%s,%s)
            """,
            (user_id, question, interpretation, mode)
        )

        reading_id = cur.lastrowid

        # -------- INSERT CARDS --------
        for i, card in enumerate(cards):

            cur.execute(
                "SELECT card_id FROM cards WHERE card_name=%s",
                (card["name"],)
            )

            result = cur.fetchone()

            if result is None:
                raise Exception(f"Card not found: {card['name']}")

            card_id = result["card_id"]

            cur.execute(
                """
                INSERT INTO reading_cards(reading_id, card_id, position, orientation)
                VALUES(%s,%s,%s,%s)
                """,
                (reading_id, card_id, i + 1, card["orientation"])
            )

        # -------- INSERT TAGS --------
        for tag in tags:

            cur.execute(
                "INSERT IGNORE INTO tags(tag_name) VALUES(%s)",
                (tag,)
            )

            cur.execute(
                "SELECT tag_id FROM tags WHERE tag_name=%s",
                (tag,)
            )

            result = cur.fetchone()

            if result is None:
                continue

            tag_id = result["tag_id"]

            cur.execute(
                """
                INSERT INTO reading_tags(reading_id, tag_id)
                VALUES(%s,%s)
                """,
                (reading_id, tag_id)
            )

        conn.commit()

        # -------- S3 IMAGE URLS --------
        image_urls = [
            f"https://{S3_BUCKET}.s3.us-east-2.amazonaws.com/{c['name']}.jpg"
            for c in cards
        ]
        

        return {
            "statusCode": 200,
            "body": json.dumps({
                "reading_id": reading_id,
                "cards": cards,
                "tags": tags,
                "interpretation": interpretation,
                "image_urls": image_urls
            })
        }

    except Exception as err:

        print("**ERROR in lambda_handler():")
        print(str(err))

        if conn is not None:
            conn.rollback()

        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": str(err)
            })
        }

    finally:

        try:
            if cur is not None:
                cur.close()

            if conn is not None:
                conn.close()

        except:
            pass