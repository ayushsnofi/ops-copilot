import os
import psycopg


def log_call(*,endpoint,model,input_tokens=None,output_tokens=None,latency_ms=None,ok=True,error=None):
    p_in=float(os.getenv("PRICE_IN_PER_1M",0))
    p_out=float(os.getenv("PRICE_OUT_PER_1M",0))

    cost=((input_tokens or 0)* p_in+(output_tokens or 0) * p_out)/1_000_000
    try:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(
                """INSERT INTO llm_calls (endpoint,model,input_tokens,output_tokens,latency_ms,cost_usd,ok,error) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",endpoint,model,input_tokens,output_tokens,latency_ms,cost,ok,error)
    except Exception:
        pass # logging should not break the user's request
