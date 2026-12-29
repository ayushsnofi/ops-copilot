import json,psycopg
from ops_copilot.prompts.sql import SYSTEM as SQL_SYSTEM,build_message
from ops_copilot.sql_guard import clean_and_check, UnsafeSQl
from ops_copilot.db import run_readonly
from ops_copilot.helper.decimal_checker import to_json

SUMMARY_SYSTEM = (
    "You answer ops questions using ONLY the query result given. Be brief. "
    "Write numbers as digits. Round percentages to 1 decimal place. "
    "Write dates as YYYY-MM-DD, and mention the date if the result includes one. "
    "If the result is empty, say no data matched."
)


def ask_question(question:str,llm)->dict:
    raw=llm.generate(build_message(question),system=SQL_SYSTEM,temperature=0, endpoint="ask-data:sql").text

    try:
        sql=clean_and_check(raw)
    except UnsafeSQl as e:
        return {"answer":"I can't answer that from the ops data.","sql":None,"refused":True,"reason":str(e)}

    try:
        rows=run_readonly(sql)
    except psycopg.Error as e:
        return {"answer":"The generated query failed.","sql":sql,"refused":False,"reason":str(e).splitlines()[0]}
    preview=json.dumps(rows[:50],default=to_json)

    answer=llm.generate(
        [{"role":"user","content":f"Question: {question}\n\n<result>\n{preview}\n</result>"}],
        system=SUMMARY_SYSTEM,endpoint="ask-data:summary",
    ).text

    return {"answer":answer,"sql":sql,"row_count":len(rows),"rows":rows[:20]}
