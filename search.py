import json
import os
import pymysql

endpoint = os.environ["endpoint"]
DB_NAME = os.environ["dbname"]
DB_USER = os.environ["username"]
DB_PASS = os.environ["pwd"]


def get_db_connection():
    return pymysql.connect(
        host=endpoint,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )


def lambda_handler(event, context):

    params = event["queryStringParameters"]

    user_id = params.get("user_id")
    tag = params.get("tag")

    conn = get_db_connection()
    cur = conn.cursor()


    query = """
    SELECT DISTINCT r.reading_id, r.question, r.created_at
    FROM readings r
    JOIN reading_tags rt ON r.reading_id = rt.reading_id
    JOIN tags t ON rt.tag_id = t.tag_id
    WHERE r.user_id=%s AND t.tag_name=%s
    ORDER BY r.created_at DESC
    """

    cur.execute(query,(user_id,tag))

    results = cur.fetchall()

    cur.close()
    conn.close()

    return {
        "statusCode":200,
        "body":json.dumps(results, default=str)
    }