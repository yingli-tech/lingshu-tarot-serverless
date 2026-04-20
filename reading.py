import json
import os
import pymysql

endpoint = os.environ["endpoint"]
DB_NAME = os.environ["dbname"]
DB_USER = os.environ["username"]
DB_PASS = os.environ["pwd"]

S3_BUCKET = os.environ["S3_BUCKET"]


def get_db_connection():
    return pymysql.connect(
        host=endpoint,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )


def lambda_handler(event, context):

    reading_id = event["pathParameters"]["reading_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    # ---- reading ----
    cur.execute(
        """
        SELECT question, interpretation, created_at
        FROM readings
        WHERE reading_id=%s
        """,
        (reading_id,)
    )

    reading = cur.fetchone()


    # ---- cards ----
    cur.execute(
        """
        SELECT c.card_name, rc.orientation, rc.position
        FROM reading_cards rc
        JOIN cards c ON rc.card_id = c.card_id
        WHERE rc.reading_id=%s
        ORDER BY rc.position
        """,
        (reading_id,)
    )

    cards = cur.fetchall()


    # ---- tags ----
    cur.execute(
        """
        SELECT t.tag_name
        FROM reading_tags rt
        JOIN tags t ON rt.tag_id = t.tag_id
        WHERE rt.reading_id=%s
        """,
        (reading_id,)
    )

    tags = [t["tag_name"] for t in cur.fetchall()]


    cur.close()
    conn.close()


    image_urls = [
        f"https://{S3_BUCKET}.s3.us-east-2.amazonaws.com/{c['card_name']}.jpg"
        for c in cards
    ]


    return {
        "statusCode":200,
        "body":json.dumps({
            "reading_id":reading_id,
            "question":reading["question"],
            "interpretation":reading["interpretation"],
            "created_at":str(reading["created_at"]),
            "cards":cards,
            "tags":tags,
            "image_urls":image_urls
        })
    }